from __future__ import annotations

import json
import types

import pytest

from asgiref.sync import sync_to_async

from backend.apps.ai_assistant.services.case_port import CasePort
from backend.apps.case_manager.models import (
    LIBRARY_FUNCTIONAL,
    CaseProject,
    FunctionalCase,
    FunctionalStep,
)
from engines.ae_harness.tools import list_tool_catalog
from engines.ae_harness.tools.case_library import (
    build_case_library_readonly_tools,
    build_case_library_tools,
)
from engines.backend_bridge.agents import card_agent as card_agent_module
from engines.backend_bridge.agents.skill_tools import domain_presets
from engines.backend_bridge.agents.tool_selection import select_tools
from engines.backend_bridge.skills.registry import list_skills

pytestmark = [pytest.mark.integration, pytest.mark.ai_assistant]

CASE_TOOLS = {
    "list_case_projects",
    "list_cases",
    "get_case",
    "create_case_project",
    "update_case_project",
    "delete_case_project",
    "create_case",
    "update_case",
    "delete_case",
}
READ_TOOLS = {"list_case_projects", "list_cases", "get_case"}


class _FakeToolkit:
    def __init__(self) -> None:
        self.tools: dict = {}

    async def add_tool(self, tool) -> None:
        self.tools[tool.name] = tool


class _FakeBundle:
    def __init__(self) -> None:
        self.agent = types.SimpleNamespace(toolkit=_FakeToolkit())
        self.api_key_env = "FAKE_KEY"


def _payload(result) -> dict:
    return json.loads(result.content[0].text)


def _tools(port=None) -> dict:
    return {tool.name: tool for tool in build_case_library_tools(port=port)}


async def _orm(func, **kwargs):
    return await sync_to_async(func, thread_sensitive=True)(**kwargs)


def test_case_management_skill_declares_case_library_tools():
    skill = next(item for item in list_skills(include_admin=True) if item.name == "case-management")

    assert skill.category == "platform"
    assert skill.tools == ({"domain": "case_library", "preset": "all"},)
    assert domain_presets()["case_library"] == {"all", "readonly"}
    assert {tool.name for tool in build_case_library_tools()} == CASE_TOOLS
    assert {tool.name for tool in build_case_library_readonly_tools()} == READ_TOOLS
    assert select_tools([{"domain": "case_library", "preset": "all"}], kind="case_authoring") == []
    assert "case_library" not in {item["domain"] for item in list_tool_catalog()}


async def test_card_agent_mounts_case_tools_only_with_skill(monkeypatch):
    monkeypatch.setattr(
        card_agent_module, "build_agent_model", lambda **kwargs: types.SimpleNamespace()
    )

    def fake_create(*args, **kwargs):
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["case-management"],
        ports={"case_library": CasePort("alice")},
    )

    assert set(bundle.agent.toolkit.tools) == CASE_TOOLS

    bare = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=[],
        ports={"case_library": CasePort("alice")},
    )

    assert bare.agent.toolkit.tools == {}


async def test_case_tools_without_port_return_readable_failure():
    tools = _tools(port=None)

    listed = _payload(await tools["list_case_projects"].call())
    deleted = _payload(await tools["delete_case"].call(project_id=1, case_id="C-1"))

    assert listed["status"] is False
    assert "用例库能力未接入" in listed["reason"]
    assert deleted["status"] is False
    assert "用例库能力未接入" in deleted["reason"]


@pytest.mark.django_db(transaction=True)
async def test_case_library_tools_round_trip_and_persist():
    tools = _tools(CasePort("alice"))

    created_project = _payload(
        await tools["create_case_project"].call(
            name="H705F 配网", library_kind="functional", description="功能用例"
        )
    )
    assert created_project["status"] is True
    project = created_project["project"]
    db_project = await _orm(CaseProject.objects.get, id=project["id"])
    assert db_project.name == "H705F 配网"
    assert db_project.created_by == "alice"
    assert db_project.library_kind == LIBRARY_FUNCTIONAL

    created_case = _payload(
        await tools["create_case"].call(
            project_id=project["id"],
            title="扫码配对成功",
            priority="P0",
            system="ANDROID",
            business_type="appliance",
            module="配网",
            precondition="已登录",
            steps=[{"action": "打开 App 扫码", "assertion": "进入配网页"}],
        )
    )
    assert created_case["status"] is True
    case = created_case["case"]
    row = await _orm(FunctionalCase.objects.get, id=case["id"])
    assert (row.title, row.priority, row.created_by) == ("扫码配对成功", "P0", "alice")
    actions = await _orm(
        lambda: list(FunctionalStep.objects.filter(case=row).values_list("action", flat=True))
    )
    assert actions == ["打开 App 扫码"]

    second_case = _payload(
        await tools["create_case"].call(
            project_id=project["id"],
            title="设备离线提示",
            priority="P1",
            module="异常",
            steps=[{"action": "断开设备", "assertion": "页面提示离线"}],
        )
    )
    assert second_case["status"] is True

    projects = _payload(await tools["list_case_projects"].call())
    assert [(item["name"], item["case_count"]) for item in projects["projects"]] == [
        ("H705F 配网", 2)
    ]

    searched = _payload(
        await tools["list_cases"].call(project_id=project["id"], keyword="扫码", priority="P0")
    )
    assert searched["matched"] == 1
    assert searched["rows"][0]["id"] == case["id"]
    assert "steps" not in searched["rows"][0]

    page = _payload(await tools["list_cases"].call(project_id=project["id"], limit=1))
    assert (page["matched"], page["returned"], page["has_more"]) == (2, 1, True)

    detail = _payload(await tools["get_case"].call(project_id=project["id"], case_id=case["id"]))
    assert detail["status"] is True
    assert detail["case"]["precondition"] == "已登录"
    assert detail["case"]["steps"][0]["assertion"] == "进入配网页"

    updated = _payload(
        await tools["update_case"].call(
            project_id=project["id"],
            case_id=case["id"],
            title="扫码配对成功-改",
            steps=[
                {"action": "打开 App 扫码", "assertion": "进入配网页"},
                {"action": "确认设备", "assertion": "配网成功"},
            ],
        )
    )
    assert updated["status"] is True
    row = await _orm(FunctionalCase.objects.get, id=case["id"])
    assert row.title == "扫码配对成功-改"
    actions = await _orm(
        lambda: list(
            FunctionalStep.objects.filter(case=row)
            .order_by("sort_order", "id")
            .values_list("action", flat=True)
        )
    )
    assert actions == ["打开 App 扫码", "确认设备"]

    renamed = _payload(
        await tools["update_case_project"].call(
            project_id=project["id"], name="H705F 配网-改", description="改过的描述"
        )
    )
    assert renamed["status"] is True
    db_project = await _orm(CaseProject.objects.get, id=project["id"])
    assert (db_project.name, db_project.description) == ("H705F 配网-改", "改过的描述")

    removed = _payload(
        await tools["delete_case"].call(project_id=project["id"], case_id=case["id"])
    )
    assert removed["status"] is True
    assert not await _orm(FunctionalCase.objects.filter(id=case["id"]).exists)
    assert not await _orm(FunctionalStep.objects.filter(action="确认设备").exists)

    removed_project = _payload(await tools["delete_case_project"].call(project_id=project["id"]))
    assert removed_project["status"] is True
    assert not await _orm(CaseProject.objects.filter(id=project["id"]).exists)


@pytest.mark.django_db(transaction=True)
async def test_case_library_tools_only_touch_own_projects():
    alice = _tools(CasePort("alice"))
    bob = _tools(CasePort("bob"))

    project = _payload(
        await alice["create_case_project"].call(name="Alice 项目", library_kind="functional")
    )["project"]
    case = _payload(
        await alice["create_case"].call(
            project_id=project["id"],
            title="Alice 用例",
            steps=[{"action": "点一下", "assertion": "有响应"}],
        )
    )["case"]

    assert _payload(await bob["list_case_projects"].call())["projects"] == []
    for tool_name, kwargs in (
        ("list_cases", {"project_id": project["id"]}),
        ("get_case", {"project_id": project["id"], "case_id": case["id"]}),
        (
            "update_case",
            {"project_id": project["id"], "case_id": case["id"], "title": "改了"},
        ),
        ("delete_case", {"project_id": project["id"], "case_id": case["id"]}),
        (
            "update_case_project",
            {"project_id": project["id"], "name": "改了"},
        ),
        ("delete_case_project", {"project_id": project["id"]}),
    ):
        result = _payload(await bob[tool_name].call(**kwargs))
        assert result["status"] is False
        assert "项目不存在" in result["reason"]

    assert await _orm(CaseProject.objects.filter(id=project["id"]).exists)
    assert await _orm(FunctionalCase.objects.filter(id=case["id"]).exists)

    invalid = _payload(
        await alice["create_case"].call(project_id=project["id"], title="空步骤", steps=[])
    )
    assert invalid["status"] is False
    assert "执行步骤不能为空" in invalid["reason"]


@pytest.mark.django_db
async def test_turn_passes_case_port_for_current_user(monkeypatch):
    from backend.apps.ai_assistant.services import assistant_threads

    captured: dict = {}

    async def fake_agent(thread_id, snapshot, **kwargs):
        captured.update(kwargs)
        return object()

    async def fake_reply(*args, **kwargs):
        return "", "", [], ""

    monkeypatch.setattr("engines.backend_bridge.agents.thread_run.thread_agent", fake_agent)
    monkeypatch.setattr(assistant_threads, "_reply", fake_reply)

    await assistant_threads._turn(
        "thread-case-port", "hi", assistant_id="A", snapshot={"user_id": "42"}
    )

    ports = captured["ports"]
    assert isinstance(ports["case_library"], CasePort)
    assert ports["case_library"].user_id == "42"
    assert "device_pool" in ports
