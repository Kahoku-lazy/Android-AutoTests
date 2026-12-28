from __future__ import annotations

import json
import types

from pathlib import Path

import pytest

from agentscope.tool import Toolkit

from engines.ae_harness.tools.device_pool import build_device_pool_tools
from engines.backend_bridge.agents import card_agent as card_agent_module
from engines.backend_bridge.skills.registry import SkillSpec, list_skills
from engines.backend_bridge.workflow import bound_roles as bound_roles_module

pytestmark = pytest.mark.integration


@pytest.fixture(autouse=True)
def _fake_model(monkeypatch):
    monkeypatch.setattr(
        card_agent_module, "build_agent_model", lambda **kwargs: types.SimpleNamespace()
    )


class FakePort:
    def __init__(self) -> None:
        self.calls: list[tuple] = []

    async def _list_devices(self) -> dict:
        return {
            "devices": [
                {
                    "name": "H6810",
                    "model": "H6810",
                    "serial": "AAA",
                    "status": "ONLINE",
                    "connection_addr": "192.168.1.5:5555",
                },
                {
                    "name": "Other",
                    "model": "X1",
                    "serial": "BBB",
                    "status": "BUSY",
                    "occupied_by": "alice",
                },
            ]
        }

    async def _connect_lan(self, addr: str, pair_port: str, pair_code: str) -> dict:
        self.calls.append(("connect", addr, pair_port, pair_code))
        return {"newly_added": 1, "devices": [{"serial": "NEW"}]}

    async def _disconnect_lan(self, serial: str) -> None:
        self.calls.append(("disconnect", serial))

    async def _activate(self, serial: str) -> str:
        self.calls.append(("activate", serial))
        return serial


def _payload(result) -> dict:
    return json.loads(result.content[0].text)


def _tools(port: FakePort) -> dict:
    return {tool.name: tool for tool in build_device_pool_tools(port=port)}


def _write_skill(root: Path, category: str, name: str, **kwargs) -> Path:
    description = kwargs.get("description", "一句话说明适用场景")
    tools = kwargs.get("tools", [{"domain": "device_pool", "preset": "all"}])
    folder = root / category / name
    folder.mkdir(parents=True, exist_ok=True)
    lines = ["---", f"name: {name}", f"description: {description}"]
    if tools is not None:
        lines.append("tools:")
        for item in tools:
            lines.append(f"  - domain: {item['domain']}")
            lines.append(f"    preset: {item['preset']}")
    lines.append("---")
    lines.append("")
    lines.append("先查看再连接，连接后用返回的 serial。")
    (folder / "SKILL.md").write_text("\n".join(lines), encoding="utf-8")
    return folder


def test_registry_recognizes_three_categories(tmp_path):
    _write_skill(tmp_path, "platform", "alpha")
    _write_skill(tmp_path, "admin", "beta")
    _write_skill(tmp_path, "general", "gamma")

    with_admin = {
        skill.name: skill.category for skill in list_skills(include_admin=True, root=tmp_path)
    }
    without_admin = {skill.name: skill.category for skill in list_skills(root=tmp_path)}

    assert with_admin == {"alpha": "platform", "beta": "admin", "gamma": "general"}
    assert without_admin == {"alpha": "platform", "gamma": "general"}


def test_registry_skips_unknown_domain_and_missing_description(tmp_path):
    _write_skill(tmp_path, "platform", "good")
    _write_skill(
        tmp_path,
        "platform",
        "bad-domain",
        tools=[{"domain": "not_a_domain", "preset": "all"}],
    )
    _write_skill(tmp_path, "platform", "bad-desc", description="")

    names = {skill.name for skill in list_skills(include_admin=True, root=tmp_path)}

    assert names == {"good"}


def test_registry_keeps_first_when_duplicated(tmp_path):
    _write_skill(tmp_path, "admin", "same-name")
    _write_skill(tmp_path, "platform", "same-name")

    skills = list_skills(include_admin=True, root=tmp_path)

    assert [skill.name for skill in skills] == ["same-name"]
    assert skills[0].category == "platform"


def test_repo_skill_declares_device_pool():
    skill = next(
        item for item in list_skills(include_admin=True) if item.name == "device-management"
    )

    assert skill.category == "platform"
    assert skill.tools == ({"domain": "device_pool", "preset": "all"},)


async def test_toolkit_registers_skill_but_not_as_tool():
    skill = next(
        item for item in list_skills(include_admin=True) if item.name == "device-management"
    )
    toolkit = Toolkit(skills_or_loaders=[skill.dir])

    instructions = await toolkit.get_skill_instructions() or ""
    names = [item["function"]["name"] for item in await toolkit.get_tool_schemas()]

    assert "device-management" in instructions
    assert "device-management" not in names
    assert "Skill" in names


async def test_list_devices_filters_by_keyword_and_status():
    tools = _tools(FakePort())

    by_keyword = _payload(await tools["list_devices"].call(keyword="h6810"))
    by_status = _payload(await tools["list_devices"].call(status="busy"))

    assert by_keyword["status"] is True
    assert [item["serial"] for item in by_keyword["devices"]] == ["AAA"]
    assert [item["serial"] for item in by_status["devices"]] == ["BBB"]
    assert by_status["devices"][0]["occupied_by"] == "alice"


async def test_list_devices_rejects_unknown_status():
    result = _payload(await _tools(FakePort())["list_devices"].call(status="sleeping"))

    assert result["status"] is False
    assert "sleeping" in result["reason"]


async def test_connect_lan_validates_address_and_pairing():
    port = FakePort()
    tools = _tools(port)

    bad_address = _payload(await tools["connect_lan_device"].call(address="192.168.1.5"))
    half_pair = _payload(
        await tools["connect_lan_device"].call(address="192.168.1.5:5555", pair_port="5556")
    )
    good = _payload(
        await tools["connect_lan_device"].call(
            address="192.168.1.5:5555", pair_port="5556", pair_code="123456"
        )
    )

    assert bad_address["status"] is False
    assert half_pair["status"] is False
    assert good["status"] is True
    assert port.calls == [("connect", "192.168.1.5:5555", "5556", "123456")]


async def test_device_tools_turn_errors_into_readable_result():
    class BrokenPort(FakePort):
        async def _disconnect_lan(self, serial: str) -> None:
            raise RuntimeError("USB 设备无删除键")

    result = _payload(await _tools(BrokenPort())["disconnect_lan_device"].call(serial="AAA"))

    assert result["status"] is False
    assert "USB" in result["reason"]


async def test_unbound_port_returns_readable_hint():
    result = _payload(await build_device_pool_tools(port=None)[0].call())

    assert result["status"] is False
    assert "设备能力未接入" in result["reason"]


class _FakeToolkit:
    def __init__(self) -> None:
        self.tools: dict[str, object] = {}

    async def add_tool(self, tool) -> None:
        self.tools[tool.name] = tool

    async def get_tool_schemas(self) -> list:
        return []


class _FakeBundle:
    def __init__(self) -> None:
        self.agent = types.SimpleNamespace(toolkit=_FakeToolkit())
        self.api_key_env = "FAKE_KEY"


async def test_card_agent_mounts_declared_tools(monkeypatch):
    captured: dict = {}

    def fake_create(*args, **kwargs):
        captured.update(kwargs)
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["device-management"],
        ports={"device_pool": FakePort()},
    )

    assert set(bundle.agent.toolkit.tools) == {
        "list_devices",
        "connect_lan_device",
        "disconnect_lan_device",
        "activate_device",
    }
    assert captured["skills_or_loaders"]


async def test_card_agent_without_skills_mounts_no_skill_tools(monkeypatch):
    def fake_create(*args, **kwargs):
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=[],
        ports={"device_pool": FakePort()},
    )

    assert bundle.agent.toolkit.tools == {}


async def test_admin_skill_only_for_admin_sessions(monkeypatch):
    specs = [
        SkillSpec(
            "device-management",
            "平台",
            "/tmp/platform",
            "platform",
            ({"domain": "device_pool", "preset": "all"},),
        ),
        SkillSpec(
            "ops-console",
            "管理",
            "/tmp/admin",
            "admin",
            ({"domain": "device_pool", "preset": "readonly"},),
        ),
    ]
    captured: list[list[str]] = []

    def fake_list_skills(*, include_admin: bool = False, root=None):
        return [item for item in specs if include_admin or item.category != "admin"]

    def fake_create(*args, **kwargs):
        captured.append(list(kwargs.get("skills_or_loaders") or []))
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "list_skills", fake_list_skills)
    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["device-management", "ops-console"],
        is_admin=False,
        ports={"device_pool": FakePort()},
    )
    await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["device-management", "ops-console"],
        is_admin=True,
        ports={"device_pool": FakePort()},
    )

    assert captured[0] == ["/tmp/platform"]
    assert captured[1] == ["/tmp/platform", "/tmp/admin"]


async def test_card_agent_dedupes_shared_tools(monkeypatch):
    specs = [
        SkillSpec(
            "alpha",
            "甲",
            "/tmp/a",
            "platform",
            ({"domain": "device_pool", "preset": "all"},),
        ),
        SkillSpec(
            "beta",
            "乙",
            "/tmp/b",
            "platform",
            ({"domain": "device_pool", "preset": "all"},),
        ),
    ]
    captured: dict = {}

    def fake_list_skills(*, include_admin: bool = False, root=None):
        return specs

    def fake_create(*args, **kwargs):
        captured.update(kwargs)
        return _FakeBundle()

    monkeypatch.setattr(card_agent_module, "list_skills", fake_list_skills)
    monkeypatch.setattr(card_agent_module, "create_agent", fake_create)

    bundle = await card_agent_module.build_card_agent(
        name="assistant",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        skills=["alpha", "beta"],
        ports={"device_pool": FakePort()},
    )

    assert len(bundle.agent.toolkit.tools) == 4


async def test_device_port_passes_initiator(monkeypatch):
    from backend.apps.ai_assistant.services import assistant_threads
    from backend.apps.device_pool import api as device_api

    seen: dict[str, str] = {}

    def fake_list(user_id: str) -> dict:
        seen["user_id"] = user_id
        return {"devices": []}

    monkeypatch.setattr(device_api, "list_devices", fake_list)

    await assistant_threads._DevicePort("42")._list_devices()

    assert seen["user_id"] == "42"


@pytest.mark.django_db
async def test_device_port_runs_orm_inside_async_context(monkeypatch):
    from backend.apps.ai_assistant.models import AIAssistant
    from backend.apps.ai_assistant.services import assistant_threads
    from backend.apps.device_pool import api as device_api

    def fake_list(user_id: str) -> dict:
        return {"devices": [], "count": AIAssistant.objects.count()}

    monkeypatch.setattr(device_api, "list_devices", fake_list)

    payload = await assistant_threads._DevicePort("")._list_devices()

    assert payload["devices"] == []


async def test_device_port_error_becomes_tool_failure(monkeypatch):
    from backend.apps.ai_assistant.services import assistant_threads
    from backend.apps.device_pool import api as device_api
    from backend.apps.device_pool.contracts import DeviceError

    def boom(user_id: str) -> dict:
        raise DeviceError("设备未注册")

    monkeypatch.setattr(device_api, "list_devices", boom)
    tool = build_device_pool_tools(port=assistant_threads._DevicePort("42"))[0]

    result = _payload(await tool.call())

    assert result["status"] is False
    assert "未注册" in result["reason"]


def test_govee_home_skill_contract():
    skill = next(item for item in list_skills(include_admin=True) if item.name == "govee-home")

    assert skill.category == "platform"
    assert skill.tools == ({"domain": "adb", "preset": "all"},)
    text = (Path(skill.dir) / "SKILL.md").read_text(encoding="utf-8")
    for marker in ("快照", ">>", "<<", "蓝色填充", "我的DIY", "保存成功"):
        assert marker in text


async def test_workflow_role_agent_registers_selected_skills(monkeypatch):
    monkeypatch.setattr(
        bound_roles_module, "build_agent_model", lambda **kwargs: types.SimpleNamespace()
    )

    binding = bound_roles_module.RoleBinding(
        run_name="执行者",
        system_prompt="执行",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        tools=({"domain": "adb", "preset": "all", "add": [], "remove": []},),
        skills=("govee-home",),
    )
    bundle, _ = await bound_roles_module.build_bound_agent(binding)

    instructions = await bundle.agent.toolkit.get_skill_instructions() or ""
    assert "govee-home" in instructions
    tool_names = [
        item["function"]["name"] for item in await bundle.agent.toolkit.get_tool_schemas()
    ]
    assert "Skill" in tool_names
    assert len(tool_names) == 17

    plain = bound_roles_module.RoleBinding(
        run_name="执行者",
        system_prompt="执行",
        provider="deepseek",
        api_key_env="FAKE_KEY",
        model_name="deepseek-flash",
        tools=({"domain": "adb", "preset": "all", "add": [], "remove": []},),
    )
    plain_bundle, _ = await bound_roles_module.build_bound_agent(plain)
    plain_names = [
        item["function"]["name"] for item in await plain_bundle.agent.toolkit.get_tool_schemas()
    ]
    assert "Skill" not in plain_names
    assert len(plain_names) == 16


async def test_workflow_role_skills_filter_admin_only(monkeypatch):
    specs = [
        SkillSpec("govee-home", "平台", "/tmp/govee", "platform", ()),
        SkillSpec("ops-console", "管理", "/tmp/ops", "admin", ()),
    ]
    captured: list = []

    def fake_list_skills(*, include_admin: bool = False, root=None):
        return [item for item in specs if include_admin or item.category != "admin"]

    def fake_create(*args, **kwargs):
        captured.append(list(kwargs.get("skills_or_loaders") or []))
        return _FakeBundle()

    monkeypatch.setattr(bound_roles_module, "list_skills", fake_list_skills)
    monkeypatch.setattr(
        bound_roles_module, "build_agent_model", lambda **kwargs: types.SimpleNamespace()
    )
    monkeypatch.setattr(bound_roles_module, "create_agent", fake_create)

    def binding(include_admin: bool):
        return bound_roles_module.RoleBinding(
            run_name="执行者",
            system_prompt="执行",
            provider="deepseek",
            api_key_env="FAKE_KEY",
            model_name="deepseek-flash",
            skills=("govee-home", "ops-console"),
            include_admin_skills=include_admin,
        )

    await bound_roles_module.build_bound_agent(binding(False))
    await bound_roles_module.build_bound_agent(binding(True))

    assert captured[0] == ["/tmp/govee"]
    assert captured[1] == ["/tmp/govee", "/tmp/ops"]
