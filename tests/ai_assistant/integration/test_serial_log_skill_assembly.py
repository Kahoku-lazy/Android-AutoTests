from __future__ import annotations

import json
import types

import pytest

from engines.ae_harness.tools import list_tool_catalog
from engines.backend_bridge.agents import card_agent as card_agent_module
from engines.backend_bridge.agents.skill_tools import domain_presets
from engines.backend_bridge.agents.tool_selection import select_tools
from engines.backend_bridge.skills.registry import list_skills

pytestmark = pytest.mark.integration


class _FakeToolkit:
    def __init__(self) -> None:
        self.tools: dict = {}

    async def add_tool(self, tool) -> None:
        self.tools[tool.name] = tool


class _FakeBundle:
    def __init__(self) -> None:
        self.agent = types.SimpleNamespace(toolkit=_FakeToolkit())
        self.api_key_env = "FAKE_KEY"


@pytest.fixture(autouse=True)
def _fake_model(monkeypatch):
    monkeypatch.setattr(
        card_agent_module, "build_agent_model", lambda **kwargs: types.SimpleNamespace()
    )


def test_serial_log_skill_visible_with_tools():
    skill = next(
        item for item in list_skills(include_admin=True) if item.name == "serial-log-analysis"
    )

    assert skill.category == "platform"
    assert skill.tools == ({"domain": "serial_log", "preset": "all"},)
    assert "serial_log" in domain_presets()


async def test_card_agent_mounts_serial_log_tools_when_skill_selected(monkeypatch):
    def fake_create(*args, **kwargs):
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["serial-log-analysis"],
    )

    assert set(bundle.agent.toolkit.tools) == {"list_serial_logs", "search_serial_log"}


async def test_card_agent_without_serial_skill_has_no_log_tools(monkeypatch):
    def fake_create(*args, **kwargs):
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=[],
    )

    assert bundle.agent.toolkit.tools == {}


def test_task_roles_and_tool_domain_dropdown_exclude_serial_log():
    selected = select_tools([{"domain": "serial_log", "preset": "all"}], kind="ui_automation")
    domains = {item["domain"] for item in list_tool_catalog()}

    assert selected == []
    assert "serial_log" not in domains


async def test_serial_log_tool_returns_json_envelope(tmp_path, monkeypatch):
    from engines.ae_harness.tools.serial_log import build_serial_log_tools, query

    logs = tmp_path / "logs"
    target = logs / "serial_logs"
    target.mkdir(parents=True)
    (target / "H6810_7005.log").write_text(
        "2026-11-10 10:00:00,000 - uart.H6810.7005 - INFO - switch_off\n", encoding="utf-8"
    )
    monkeypatch.setattr(query, "_REPO_ROOT", tmp_path)
    monkeypatch.setattr(query, "_LOGS_ROOT", logs)
    tools = {item.name: item for item in build_serial_log_tools()}

    result = await tools["search_serial_log"].call(
        directory="logs/serial_logs",
        sku="H6810",
        start="2026-11-10",
        end="2026-11-10",
        pattern="switch",
    )
    payload = json.loads(result.content[0].text)

    assert payload["conclusion"] == "ok"
    assert payload["hits"][0]["text"] == "switch_off"
