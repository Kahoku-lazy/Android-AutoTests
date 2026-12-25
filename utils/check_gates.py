from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent

PY_SCOPES = [
    "backend/apps/",
    "backend/config/",
    "backend/gateway/",
    "backend/shared/",
    "backend/models/",
]
SKIP_DIRS = {"node_modules", "__pycache__", ".venv", "venv", "dist", ".git", ".pytest_cache"}
TAIL_LINES = 20


@dataclass(frozen=True)
class Gate:
    name: str
    desc: str
    blocking: bool
    run: Callable[[], tuple[bool, list[str]]]


def _env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("DJANGO_SETTINGS_MODULE", "backend.config.settings")
    if extra:
        env.update(extra)
    return env


def _run_command(cmd: list[str], env: dict[str, str] | None = None) -> tuple[bool, list[str]]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=_env(env),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        return False, [f"未找到命令：{cmd[0]}（环境缺失按失败处理，不跳过）"]
    lines = (proc.stdout + proc.stderr).strip().splitlines()
    return proc.returncode == 0, lines[-TAIL_LINES:]


def _iter_files(roots: list[str], suffixes: set[str]):
    for root in roots:
        base = ROOT / root
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in suffixes:
                continue
            if SKIP_DIRS & set(path.parts):
                continue
            yield path


def _scan_lines(
    roots: list[str],
    suffixes: set[str],
    pattern: str,
    excludes: tuple[str, ...] = (),
    exclude_patterns: tuple[str, ...] = (),
) -> list[str]:
    pattern_rx = re.compile(pattern, re.ASCII)
    exclude_rx = [re.compile(p, re.ASCII) for p in exclude_patterns]
    hits: list[str] = []
    for path in _iter_files(roots, suffixes):
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            if not pattern_rx.search(line):
                continue
            if any(token in line for token in excludes):
                continue
            if any(exc.search(line) for exc in exclude_rx):
                continue
            hits.append(f"{path.relative_to(ROOT).as_posix()}:{lineno}: {line.strip()}")
    return hits


def business_asset_gate() -> Gate:
    def run() -> tuple[bool, list[str]]:
        lines: list[str] = []
        for rel in FORBIDDEN_ASSET_PATHS:
            if (ROOT / rel).exists():
                lines.append(f"{rel}：已禁用资产路径重新出现")
        for directory in BUSINESS_ASSET_DIRS:
            if not directory.is_dir():
                continue
            for path in sorted(directory.rglob("*")):
                if not path.is_file():
                    continue
                try:
                    rel = path.relative_to(ROOT).as_posix()
                except ValueError:
                    rel = path.as_posix()
                body = path.read_text(encoding="utf-8", errors="ignore").lower()
                for token in RESTRICTED_VENDOR_TOKENS:
                    if token in rel.lower() or token in body:
                        lines.append(f"{rel}：命中受限厂商标识")
                        break
        return (not lines, lines)

    return Gate(
        "business-asset",
        "业务资产（受管目录禁厂商标识 / 禁用路径不复活）",
        blocking=True,
        run=run,
    )


BUSINESS_ASSET_DIRS = (ROOT / "engines" / "agents" / "config" / "data" / "app_info",)
FORBIDDEN_ASSET_PATHS = (
    "engines/agents/config/data/app_info/govee_home.md",
    "engines/ae_harness/workflow/sop/steps/govee_widget.yaml",
)
RESTRICTED_VENDOR_TOKENS = ("govee",)


def module_responsibility_gate() -> Gate:
    def _run() -> tuple[bool, list[str]]:
        checks = [
            (
                "boundary",
                [sys.executable, "-m", "utils.gen_arch_stats", "--check-boundaries"],
                {"DJANGO_SECRET_KEY": "local-check-key-not-for-prod"},
            ),
            ("linting", [sys.executable, "-m", "utils.linting"], None),
        ]
        ok = True
        lines: list[str] = []
        for label, cmd, env in checks:
            passed, output = _run_command(cmd, env)
            ok = ok and passed
            lines.extend(f"[{label}] {line}" for line in output)
        return ok, lines

    return Gate(
        "module-responsibility",
        "模块单一职责（跨 App 边界 + 模块依赖允许清单/禁止合同）",
        True,
        _run,
    )


def secrets_leak_gate() -> Gate:
    rules = [
        (
            "cred-password",
            [*PY_SCOPES, "engines"],
            {".py"},
            r"password\s*=\s*'[^']+'",
            (r"password\s*=\s*''", "PASSWORD"),
            (),
        ),
        (
            "cred-apikey",
            [*PY_SCOPES[:-1], "engines"],
            {".py"},
            r"(api_key|apikey|API_KEY)\s*=\s*'sk-[A-Za-z0-9]+'",
            (),
            (),
        ),
        (
            "cred-default-pwd",
            PY_SCOPES[:-1],
            {".py"},
            r"'admin123'|'autotests2026'|'password'\s*[:=]",
            ("PASSWORD", "test", "__pycache__"),
            (),
        ),
        (
            "cred-secret",
            [*PY_SCOPES[:-1], "engines"],
            {".py"},
            r"(secret_key|SECRET_KEY|private_key)\s*=\s*'[^']+'",
            ("os.environ", "getenv"),
            (),
        ),
        (
            "cred-frontend",
            ["frontend/src"],
            {".js", ".vue", ".ts"},
            r"(api_key|password|token|secret)\s*[=:]\s*['\"]\w{8,}",
            ("node_modules", ".test."),
            (r"[:.\-](api_key|password|token|secret)\s*[=:]",),
        ),
    ]

    def _run() -> tuple[bool, list[str]]:
        lines: list[str] = []
        for label, roots, suffixes, pattern, excludes, exclude_patterns in rules:
            hits = _scan_lines(roots, suffixes, pattern, excludes, exclude_patterns)
            lines.extend(f"[{label}] {hit}" for hit in hits)
        asset_ok, asset_lines = business_asset_gate().run()
        lines.extend(f"[business-asset] {line}" for line in asset_lines)
        return not lines and asset_ok, lines

    return Gate(
        "secrets-leak",
        "明文密钥与业务数据泄露（凭据 + 受管业务资产）",
        True,
        _run,
    )


def build_gates() -> list[Gate]:
    return [module_responsibility_gate(), secrets_leak_gate()]


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="本地质量门禁执行器")
    parser.add_argument("--only", default="", help="只运行指定门禁，逗号分隔")
    parser.add_argument("--list", action="store_true", help="列出门禁，不执行")
    parser.add_argument("--dry-run", action="store_true", help="只打印将运行的门禁，不执行")
    args = parser.parse_args()

    gates = build_gates()
    if args.list:
        for gate in gates:
            mark = "阻塞" if gate.blocking else "告警"
            print(f"  [{mark}] {gate.name:<24} {gate.desc}")
        return 0

    if args.only:
        wanted = [name.strip() for name in args.only.split(",") if name.strip()]
        known = {gate.name for gate in gates}
        unknown = sorted(set(wanted) - known)
        if unknown:
            print(f"未知门禁：{', '.join(unknown)}")
            print(f"可用门禁：{', '.join(sorted(known))}")
            return 2
        gates = [gate for gate in gates if gate.name in set(wanted)]

    if args.dry_run:
        for gate in gates:
            mark = "阻塞" if gate.blocking else "告警"
            print(f"  [{mark}] {gate.name}")
        print(f"\n共 {len(gates)} 条")
        return 0

    results: list[tuple[Gate, bool, list[str], float]] = []
    for gate in gates:
        started = time.perf_counter()
        ok, lines = gate.run()
        results.append((gate, ok, lines, time.perf_counter() - started))

    print("=" * 62)
    print("  本地质量门禁")
    print("=" * 62)
    for gate, ok, lines, _ in results:
        if lines and not ok:
            print(f"\n── {gate.desc} ──")
            for line in lines:
                print(f"   {line}")

    print("\n" + "=" * 62)
    blocking_failed = 0
    for gate, ok, _, elapsed in results:
        mark = "PASS" if ok else ("FAIL" if gate.blocking else "WARN")
        if not ok and gate.blocking:
            blocking_failed += 1
        print(f"  {mark}  {gate.name:<22} {elapsed:6.1f}s  {gate.desc}")

    passed = sum(1 for gate, ok, _, _ in results if ok)
    print("=" * 62)
    print(f"  阻塞项 {passed}/{len(results)} 通过，{blocking_failed} 失败")
    print(f"  门禁耗时合计 {sum(elapsed for _, _, _, elapsed in results):.1f}s")
    print("=" * 62)
    return exit_code(results)


def exit_code(results: "list[tuple[Gate, bool, list[str], float]]") -> int:
    return 1 if any(gate.blocking and not ok for gate, ok, *_ in results) else 0


if __name__ == "__main__":
    sys.exit(main())
