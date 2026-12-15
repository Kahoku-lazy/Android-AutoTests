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


class FakeLogPort:
    async def _list_logs(self) -> dict:
        return {"status": True, "conclusion": "ok", "sources": []}

    async def _search_logs(self, params: dict) -> dict:
        return {"status": True, "conclusion": "no_match", "sku": params.get("sku", "")}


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
        log_port=FakeLogPort(),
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
        log_port=FakeLogPort(),
    )

    assert bundle.agent.toolkit.tools == {}


def test_task_roles_and_tool_domain_dropdown_exclude_serial_log():
    selected = select_tools([{"domain": "serial_log", "preset": "all"}], kind="ui_automation")
    domains = {item["domain"] for item in list_tool_catalog()}

    assert selected == []
    assert "serial_log" not in domains


async def test_log_port_adapter_forwards_through_query_and_api(monkeypatch):
    from backend.apps.ai_assistant.services import assistant_threads
    from backend.apps.serial_log import api as serial_api
    from engines.uart_log import query as query_module

    monkeypatch.setattr(
        serial_api,
        "list_port_specs",
        lambda: [{"port": 7005, "sku": "H6810", "origin": "config", "enabled": True}],
    )
    captured: dict = {}

    def fake_list_sources(specs, directory=None):
        captured["list_specs"] = specs
        return {"status": True, "conclusion": "ok", "sources": []}

    def fake_search(params, specs, directory=None):
        captured["search"] = (params, specs)
        return {"status": True, "conclusion": "no_match"}

    monkeypatch.setattr(query_module, "list_sources", fake_list_sources)
    monkeypatch.setattr(query_module, "search", fake_search)

    port = assistant_threads._LogPort("42")
    listed = await port._list_logs()
    searched = await port._search_logs({"sku": "H6810", "pattern": "switch"})

    assert listed["status"] is True
    assert captured["list_specs"] == [
        {"port": 7005, "sku": "H6810", "origin": "config", "enabled": True, "listening": False}
    ]
    assert searched["conclusion"] == "no_match"
    assert captured["search"][0] == {"sku": "H6810", "pattern": "switch"}
    assert captured["search"][1][0]["port"] == 7005


async def test_serial_log_tool_returns_json_envelope():
    from engines.ae_harness.tools.serial_log import build_serial_log_tools

    tools = {item.name: item for item in build_serial_log_tools(port=FakeLogPort())}
    result = await tools["search_serial_log"].call(sku="H6810")

    payload = json.loads(result.content[0].text)
    assert payload["conclusion"] == "no_match" and payload["sku"] == "H6810"
