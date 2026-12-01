from __future__ import annotations

import json
import re
import subprocess
import sys

from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODEL_DIR = ROOT / "dev_docs" / "ARCH_PRD" / "arch-model"
OUT_HTML = ROOT / "dev_docs" / "ARCH_PRD" / "ARCH-架构总览.html"
OUT_DATA = ROOT / "dev_docs" / "ARCH_PRD" / "arch-hub.data.json"

FE_EXTS = {".vue", ".ts", ".js", ".css"}
SKIP_DIRS = {"__pycache__", "node_modules", ".venv", "migrations"}

ENGINE_IMPORT_RE = re.compile(r"^\s*(?:from|import)\s+engines\.([A-Za-z_][\w]*)", re.MULTILINE)
ENGINE_REVERSE_RE = re.compile(r"^\s*(?:from|import)\s+(django|backend\.apps|apps)\b", re.MULTILINE)
API_CLIENT_RE = re.compile(r"shared/api-client")


def _json_load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_model():
    layers = _json_load(MODEL_DIR / "layers.json")
    modules = _json_load(MODEL_DIR / "modules.json")
    diagrams = [_json_load(path) for path in sorted((MODEL_DIR / "diagrams").glob("*.json"))]
    return layers, modules, diagrams


def _iter_files(base: Path, exts: set[str]):
    if not base.exists():
        return []
    found = []
    for path in base.rglob("*"):
        if path.is_dir():
            continue
        if path.suffix not in exts:
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        found.append(path)
    return found


def _count_lines(files):
    total = 0
    for path in files:
        try:
            total += len(path.read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError:
            continue
    return total


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _source_app(path_text: str) -> str:
    parts = Path(path_text).parts
    if len(parts) >= 3 and parts[0] == "backend" and parts[1] == "apps":
        return parts[2]
    if len(parts) >= 2 and parts[0] == "backend" and parts[1] == "gateway":
        return "gateway"
    if len(parts) >= 2 and parts[0] == "frontend":
        return "frontend"
    return "backend"


def _module_exts(kind: str):
    if kind in {"frontend_module", "frontend_shared"}:
        return FE_EXTS
    return {".py"}


def scan_module_facts(modules_cfg):
    app_facts = {app["name"]: app for app in _safe(lambda: _stats().scan_django_apps(), [])}
    fe_facts = {item["name"]: item for item in _safe(lambda: _stats().scan_frontend_modules(), [])}
    facts = {}
    for module in modules_cfg["modules"]:
        base = ROOT / module["path"]
        files = _iter_files(base, _module_exts(module["kind"]))
        entry = ROOT / module["entry"]
        item = {
            "exists": base.exists(),
            "entry_ok": entry.exists(),
            "files": len(files),
            "loc": _count_lines(files),
            "tables": 0,
            "table_names": [],
            "endpoints": 0,
            "tests": 0,
        }
        if module["kind"] == "django_app" and module["id"] in app_facts:
            app = app_facts[module["id"]]
            item["tables"] = app.get("table_count", 0)
            item["table_names"] = app.get("tables", [])
            item["endpoints"] = app.get("endpoint_count", 0)
        if module["kind"] == "frontend_module" and module["id"].replace("fe.", "") in fe_facts:
            item["endpoints"] = 0
        item["tests"] = _count_tests(module)
        facts[module["id"]] = item
    return facts, app_facts, fe_facts


def _count_tests(module):
    if module["kind"] == "frontend_module":
        return _count_specs(ROOT / "frontend" / "tests" / module["id"].replace("fe.", ""))
    if module["kind"] == "frontend_shared":
        return _count_specs(ROOT / "frontend" / "tests" / "shared")
    if module["kind"] == "django_app":
        needle = f"apps.{module['id']}"
    elif module["kind"] == "engine":
        needle = f"engines.{module['id'].replace('eng.', '')}"
    else:
        needle = f"backend.{module['id']}"
    return sum(1 for text in _test_files() if needle in text)


def _count_specs(directory: Path) -> int:
    if not directory.exists():
        return 0
    return sum(1 for _ in directory.rglob("*.spec.ts"))


_TEST_CACHE = None


def _test_files():
    global _TEST_CACHE
    if _TEST_CACHE is not None:
        return _TEST_CACHE
    items = []
    tests_dir = ROOT / "tests"
    if tests_dir.exists():
        for path in sorted(tests_dir.rglob("test_*.py")):
            try:
                items.append(path.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                continue
    _TEST_CACHE = items
    return items


_STATS_MODULE = None


def _stats():
    global _STATS_MODULE
    if _STATS_MODULE is None:
        from utils import gen_arch_stats as module

        _STATS_MODULE = module
    return _STATS_MODULE


def _safe(fn, default):
    try:
        return fn()
    except Exception:
        return default


def scan_edges(modules_cfg):
    known = {module["id"] for module in modules_cfg["modules"]}
    edges = defaultdict(lambda: {"count": 0, "samples": []})

    def add(src, dst, kind, sample=None):
        if not src or not dst or src == dst:
            return
        if src not in known or dst not in known:
            return
        bucket = edges[(src, dst, kind)]
        bucket["count"] += 1
        if sample and len(bucket["samples"]) < 3 and sample not in bucket["samples"]:
            bucket["samples"].append(sample)

    cross = _safe(lambda: _stats().scan_cross_app_imports(), {})
    for target_app, sources in cross.items():
        if target_app not in known:
            continue
        for sample in sources:
            add(_source_app(sample), target_app, "import", sample)

    engine_names = {
        module["id"].replace("eng.", "")
        for module in modules_cfg["modules"]
        if module["kind"] == "engine"
    }
    for path in _iter_files(ROOT / "backend", {".py"}):
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        src = _source_app(_rel(path))
        for match in ENGINE_IMPORT_RE.finditer(content):
            name = match.group(1)
            if name in engine_names:
                add(src, f"eng.{name}", "inject", _rel(path))

    for path in _iter_files(ROOT / "frontend" / "src" / "modules", FE_EXTS):
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not API_CLIENT_RE.search(content):
            continue
        parts = path.relative_to(ROOT / "frontend" / "src" / "modules").parts
        add(f"fe.{parts[0]}", "fe.shared", "http", _rel(path))

    node_edges = []
    for (src, dst, kind), bucket in sorted(edges.items()):
        node_edges.append(
            {
                "from": src,
                "to": dst,
                "kind": kind,
                "count": bucket["count"],
                "samples": bucket["samples"],
            }
        )
    return node_edges


def scan_reverse_violations():
    hits = []
    for path in _iter_files(ROOT / "engines", {".py"}):
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for match in ENGINE_REVERSE_RE.finditer(content):
            line_no = content[: match.start()].count("\n") + 1
            hits.append({"file": _rel(path), "line": line_no, "target": match.group(1)})
    return hits


def _git_rev():
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return "—"


def compute_totals(modules_cfg, facts):
    totals = {
        "apps": 0,
        "tables": 0,
        "endpoints": 0,
        "modules": 0,
        "files": 0,
        "loc": 0,
        "prefixes": 0,
    }
    prefixes = set()
    for module in modules_cfg["modules"]:
        item = facts[module["id"]]
        if module["kind"] == "django_app":
            totals["apps"] += 1
            totals["tables"] += item["tables"]
            totals["endpoints"] += item["endpoints"]
            for table in item["table_names"]:
                if "_" in table:
                    prefixes.add(table.split("_", 1)[0])
        elif module["kind"] in {"frontend_module", "frontend_shared"}:
            totals["files"] += item["files"]
            totals["loc"] += item["loc"]
        elif module["kind"] == "engine":
            totals["files"] += item["files"]
            totals["loc"] += item["loc"]
        if module["kind"] == "frontend_module":
            totals["modules"] += 1
    totals["prefixes"] = len(prefixes)
    totals["table_prefixes"] = sorted(prefixes)
    return totals


def total_context(name: str, totals, facts):
    if name == "frontend":
        return {"modules": totals["modules"], "files": totals["files"], "loc": totals["loc"]}
    if name == "backend_apps":
        return {
            "apps": totals["apps"],
            "endpoints": totals["endpoints"],
            "tables": totals["tables"],
        }
    if name == "storage":
        return {"tables": totals["tables"], "prefixes": totals["prefixes"]}
    if name == "engine_hw":
        files = sum(facts[k]["files"] for k in ("eng.device", "eng.uart_log", "eng.vision"))
        loc = sum(facts[k]["loc"] for k in ("eng.device", "eng.uart_log", "eng.vision"))
        return {"files": files, "loc": loc}
    return {}


def _fmt(template: str, ctx: dict) -> str:
    if not template:
        return ""
    keys = re.findall(r"\{(\w+)\}", template)
    if any(key not in ctx for key in keys):
        return ""
    return template.format(**ctx)


def resolve_diagrams(diagrams, modules_cfg, facts, totals):
    known = {module["id"] for module in modules_cfg["modules"]}
    resolved = []
    issues = []
    for diagram in diagrams:
        nodes = []
        for node in diagram["nodes"]:
            ctx = {}
            if node.get("module"):
                if node["module"] not in known:
                    issues.append(
                        f"图 {diagram['id']} 节点 {node['id']} 引用了未登记的模块 {node['module']}"
                    )
                ctx = facts.get(node["module"], {})
            elif node.get("total"):
                ctx = total_context(node["total"], totals, facts)
            quant = _fmt(node.get("quant", ""), ctx)
            nodes.append(
                {
                    "id": node["id"],
                    "col": node["col"],
                    "row": node["row"],
                    "title": node.get("title", ""),
                    "sub": node.get("sub", ""),
                    "quant": quant,
                    "tone": node.get("tone", "channel"),
                }
            )
        node_ids = {node["id"] for node in nodes}
        edges = []
        for edge in diagram["edges"]:
            if edge["from"] not in node_ids or edge["to"] not in node_ids:
                issues.append(f"图 {diagram['id']} 边 {edge['from']}→{edge['to']} 端点不存在")
                continue
            edges.append(edge)
        boundary = diagram.get("boundary")
        boundaries = list(diagram.get("boundaries") or [])
        for item in ([boundary] if boundary else []) + boundaries:
            for ref in item.get("nodes", []):
                if ref not in node_ids:
                    issues.append(f"图 {diagram['id']} 边界框引用了不存在的节点 {ref}")
        resolved.append(
            {
                "id": diagram["id"],
                "title": diagram["title"],
                "question": diagram.get("question", ""),
                "caption": diagram.get("caption", ""),
                "view": diagram["view"],
                "cols": diagram["cols"],
                "rows": diagram["rows"],
                "node_w": diagram.get("node_w", 240),
                "node_h": diagram.get("node_h", 88),
                "nodes": nodes,
                "edges": edges,
                "boundary": boundary,
                "boundaries": boundaries,
            }
        )
    return resolved, issues


def check_model(modules_cfg, facts, diagrams, layers_cfg):
    registered = {module["id"] for module in modules_cfg["modules"]}
    layer_ids = {layer["id"] for layer in layers_cfg["layers"]}
    issues = {"unregistered": [], "dangling": [], "missing_entry": [], "bad_layer": []}

    for app_dir in sorted((ROOT / "backend" / "apps").glob("*/")):
        if app_dir.name.startswith("__"):
            continue
        if app_dir.name not in registered:
            issues["unregistered"].append(_rel(app_dir))
    for engine_dir in sorted((ROOT / "engines").glob("*/")):
        if engine_dir.name.startswith("__"):
            continue
        if f"eng.{engine_dir.name}" not in registered:
            issues["unregistered"].append(_rel(engine_dir))
    for module_dir in sorted((ROOT / "frontend" / "src" / "modules").glob("*/")):
        if f"fe.{module_dir.name}" not in registered:
            issues["unregistered"].append(_rel(module_dir))

    for module in modules_cfg["modules"]:
        item = facts[module["id"]]
        if not item["exists"]:
            issues["dangling"].append(f"{module['id']} → {module['path']}")
        if not item["entry_ok"]:
            issues["missing_entry"].append(f"{module['id']} → {module['entry']}")
        if module["layer"] not in layer_ids:
            issues["bad_layer"].append(f"{module['id']} → {module['layer']}")

    _, diagram_issues = resolve_diagrams(
        diagrams, modules_cfg, facts, compute_totals(modules_cfg, facts)
    )
    issues["diagram"] = diagram_issues
    return issues


def collect_gates(issues, reverse_hits):
    orm_new, orm_known = _safe(lambda: _stats().scan_orm_write_violations(), ([], []))
    imp_new, imp_known = _safe(lambda: _stats().scan_cross_app_internal_imports(), ([], []))
    eng_new, eng_known = _safe(lambda: _stats().scan_engine_leak_violations(), ([], []))
    sizes = _safe(lambda: _stats().scan_file_size_violations(), [])
    return {
        "boundary": {
            "orm_new": len(orm_new),
            "orm_known": len(orm_known),
            "import_new": len(imp_new),
            "import_known": len(imp_known),
            "engine_new": len(eng_new),
            "engine_known": len(eng_known),
            "reverse": reverse_hits,
        },
        "size": {"count": len(sizes), "items": sizes},
        "model": {
            "unregistered": issues["unregistered"],
            "dangling": issues["dangling"],
            "missing_entry": issues["missing_entry"],
            "bad_layer": issues["bad_layer"],
            "diagram": issues["diagram"],
        },
    }


def build_data():
    layers_cfg, modules_cfg, diagrams = load_model()
    facts, _, _ = scan_module_facts(modules_cfg)
    totals = compute_totals(modules_cfg, facts)
    resolved, diagram_issues = resolve_diagrams(diagrams, modules_cfg, facts, totals)
    issues = check_model(modules_cfg, facts, diagrams, layers_cfg)
    edges = scan_edges(modules_cfg)
    reverse_hits = scan_reverse_violations()
    gates = collect_gates(issues, reverse_hits)
    totals["fe_with_client"] = sum(
        1
        for edge in edges
        if edge["to"] == "fe.shared"
        and any(
            module["id"] == edge["from"] and module["kind"] == "frontend_module"
            for module in modules_cfg["modules"]
        )
    )

    modules = []
    for module in modules_cfg["modules"]:
        item = dict(facts[module["id"]])
        item.pop("table_names", None)
        modules.append({**module, "stats": item})

    return {
        "generated_at": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S%z"),
        "git_rev": _git_rev(),
        "layers": layers_cfg,
        "modules": modules,
        "totals": totals,
        "edges": edges,
        "gates": gates,
        "diagrams": resolved,
        "diagram_issues": diagram_issues,
    }


def _report(issues):
    lines = []
    for key, label in (
        ("unregistered", "代码里有、模型未登记"),
        ("dangling", "模型登记了、代码不存在"),
        ("missing_entry", "对外入口不存在"),
        ("bad_layer", "层 id 未在 layers.json 声明"),
        ("diagram", "图引用问题"),
    ):
        items = issues.get(key) or []
        if not items:
            continue
        lines.append(f"[{label}] {len(items)} 条")
        for item in items:
            lines.append(f"  - {item}")
    return lines


def main(argv):
    action = argv[1] if len(argv) > 1 else "build"
    if action not in {"build", "check"}:
        print("用法: python -m utils.arch_hub build|check")
        return 2

    data = build_data()
    report = _report(data["gates"]["model"])
    if action == "check":
        if report:
            print("模型与代码不一致：")
            print("\n".join(report))
            return 1
        print("模型与代码一致：无未登记模块、无悬空登记、无图引用问题")
        return 0

    from utils.arch_hub_render import render

    OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
    OUT_DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_HTML.write_text(render(data), encoding="utf-8")

    print(f"数据 → {_rel(OUT_DATA)}")
    print(f"页面 → {_rel(OUT_HTML)}")
    print(
        "模块 {modules} · App {apps} · 表 {tables} · 端点 {endpoints} · 前缀 {prefixes}".format(
            **data["totals"]
        )
    )
    print(f"边 {len(data['edges'])} 条 · 图 {len(data['diagrams'])} 张")
    if report:
        print("")
        print("模型与代码不一致（不阻断）：")
        print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
