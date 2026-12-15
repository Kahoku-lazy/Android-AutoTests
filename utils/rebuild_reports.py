from __future__ import annotations

import argparse
import hashlib
import json
import shutil

from pathlib import Path

from engines.ae_harness.event.report_model import build_aligned_report, write_report
from engines.backend_bridge.reports import REPORT_ROOT

__all__ = ["rebuild_run", "main"]

ROOT = Path(__file__).resolve().parent.parent
BACKUP_ROOT = ROOT / "temps" / "report-backup"


def _load(path: Path) -> dict | None:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return payload if isinstance(payload, dict) else None


def _media_dir(aligned_path: Path, old: dict | None) -> Path:
    if isinstance(old, dict):
        media = old.get("media") if isinstance(old.get("media"), dict) else {}
        name = str(media.get("dir") or "")
        if name:
            return aligned_path.parent / name
    return aligned_path.parent / f"{aligned_path.stem}.media"


def _summary(report: dict) -> str:
    meta = report.get("meta") if isinstance(report.get("meta"), dict) else {}
    phases = report.get("phases") or []
    checks = report.get("checks") or []
    failed = sum(1 for item in checks if item.get("state") == "failed")
    unrun = sum(1 for item in checks if item.get("state") == "unrun")
    verdict = "PASS" if meta.get("ok") else "FAIL"
    return f"{verdict} 分组={len(phases)} 未通过={failed} 未执行={unrun} 结论={meta.get('verdict') or '—'}"


def rebuild_run(aligned_path: Path, *, apply: bool) -> str:
    document = _load(aligned_path)
    if document is None:
        return "跳过：对齐记录读不出"
    report_path = aligned_path.with_name(f"{aligned_path.stem[: -len('.aligned')]}.report.json")
    old = _load(report_path) if report_path.is_file() else None
    if isinstance(old, dict):
        meta = old.get("meta") if isinstance(old.get("meta"), dict) else {}
        if str(meta.get("source") or "") != "aligned":
            return "跳过：不是对齐记录派的报告"
    report = build_aligned_report(document, media_dir=_media_dir(aligned_path, old))
    line = f"{report_path.parent.name} {_summary(report)}"
    if not apply:
        return f"{line}（干跑）"
    source_root = report_path.parent.parent.resolve()
    source_key = hashlib.sha1(str(source_root).encode("utf-8")).hexdigest()[:8]
    target_backup = BACKUP_ROOT / f"{source_root.name}-{source_key}" / report_path.parent.name
    target_backup.mkdir(parents=True, exist_ok=True)
    if report_path.is_file():
        backup = target_backup / report_path.name
        if not backup.exists():
            shutil.copyfile(report_path, backup)
    write_report(report, report_path)
    return f"{line}（已写盘）"


def _targets(root: Path, run: str, rebuild_all: bool) -> list[Path]:
    if rebuild_all:
        return sorted(root.glob("*/*.aligned.json"))
    return sorted((root / run).glob("*.aligned.json"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="用对齐记录重建报告文档")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--run", help="单个运行目录名，如 20261211_162434")
    group.add_argument("--all", action="store_true", help="重建全部运行")
    parser.add_argument("--apply", action="store_true", help="真正写盘（默认只干跑）")
    parser.add_argument("--root", default="", help="报告根目录，默认取 REPORT_ROOT")
    args = parser.parse_args(argv)

    root = Path(args.root) if args.root else Path(REPORT_ROOT)
    targets = _targets(root, args.run or "", args.all)
    if not targets:
        print(f"没有找到对齐记录：{root}")  # noqa: T201 - 命令行工具的输出
        return 1
    skipped = 0
    for aligned_path in targets:
        line = rebuild_run(aligned_path, apply=args.apply)
        if line.startswith("跳过"):
            skipped += 1
        print(line)  # noqa: T201 - 命令行工具的输出
    print(f"共 {len(targets)} 份，跳过 {skipped} 份")  # noqa: T201 - 命令行工具的输出
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
