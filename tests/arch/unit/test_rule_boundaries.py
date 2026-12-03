from __future__ import annotations

import re

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]

pytestmark = [pytest.mark.unit, pytest.mark.arch]

KNOWN_ENGINE_ERRORS = frozenset(
    {
        "AdbError",
        "SopSpecError",
        "BudgetExceeded",
        "RunCancelled",
        "ToolSelectionError",
        "EngineConnectError",
        "SystemNotSupported",
    }
)


def python_files(root: Path) -> list[Path]:
    return [path for path in root.rglob("*.py") if "__pycache__" not in path.parts]


def script_source(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    if path.suffix != ".vue":
        return source
    start = source.find("<script")
    if start < 0:
        return ""
    start = source.find(">", start)
    end = source.find("</script>", start)
    if start < 0 or end < 0:
        return ""
    return source[start + 1 : end]


def imports_task_surface(path: Path) -> bool:
    source = script_source(path)
    if re.search(r"""["'`][^"'`]*task-list(?:["'/]|$)""", source):
        return True
    return re.search(r"""["'`]\/tasks(?:["'`/?]|$)""", source) is not None


def engine_error_names() -> set[str]:
    pattern = re.compile(
        r"^class (\w+)\((?:Exception|BaseException|RuntimeError|ValueError|TypeError)\)", re.M
    )
    found = set()
    for path in python_files(ROOT / "engines"):
        found.update(pattern.findall(path.read_text(encoding="utf-8")))
    return found


def test_operator_group_query_stays_in_three_files():
    found = set()
    for path in python_files(ROOT / "backend"):
        if "migrations" in path.parts:
            continue
        if "groups__name=OPERATOR_GROUP" in path.read_text(encoding="utf-8"):
            found.add(path.relative_to(ROOT))
    assert found == {
        Path("backend/shared/users.py"),
        Path("backend/apps/ops_console/api.py"),
    }


def test_operator_membership_write_stays_in_accounts_api():
    found = set()
    for path in python_files(ROOT / "backend"):
        if "migrations" in path.parts:
            continue
        source = path.read_text(encoding="utf-8")
        if "user.groups.add" in source or "user.groups.remove" in source:
            found.add(path.relative_to(ROOT))
    assert found == {Path("backend/apps/accounts/api.py")}


def test_engine_custom_errors_match_registry():
    found = engine_error_names()
    assert found == KNOWN_ENGINE_ERRORS


def test_ai_assistant_frontend_has_no_task_entry():
    root = ROOT / "frontend" / "src" / "modules" / "ai-assistant"
    leaked = sorted(
        path.relative_to(ROOT).as_posix()
        for path in root.rglob("*")
        if path.suffix in {".ts", ".vue", ".js"} and imports_task_surface(path)
    )
    assert leaked == []


def test_agent_report_read_has_one_frontend_exit():
    found = set()
    for path in (ROOT / "frontend" / "src").rglob("*"):
        if path.suffix not in {".ts", ".vue", ".js"}:
            continue
        if "/ai/agent-reports/" in path.read_text(encoding="utf-8"):
            found.add(path.relative_to(ROOT))
    assert found == {Path("frontend/src/modules/task-list/api/tasks.ts")}
