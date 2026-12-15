from __future__ import annotations

from dataclasses import dataclass

from engines.ae_harness.agents.creator import (
    AgentBundle,
    build_agent_model,
    create_agent,
)
from engines.ae_harness.middleware import ObservationMiddleware
from engines.ae_harness.tools import build_adb_readonly_tools
from engines.backend_bridge.agents.run_params import apply_run_params
from engines.backend_bridge.agents.tool_selection import select_tools
from engines.backend_bridge.workflow.roles import SopRoles

__all__ = ["RoleBinding", "build_bound_roles"]


@dataclass(frozen=True)
class RoleBinding:
    run_name: str
    system_prompt: str
    provider: str
    api_key_env: str
    model_name: str
    base_url: str = ""
    credential_type: str = ""
    connection: dict | None = None
    model_class: str = ""
    input_types: tuple[str, ...] = ()
    parameters: dict | None = None
    model_config_id: int | None = None
    tools: tuple[dict, ...] = ()


def _readonly_intersection(selections: tuple[dict, ...] | list[dict]) -> list:
    selected = select_tools(list(selections))
    readonly = {tool.name for tool in build_adb_readonly_tools()}
    return [tool for tool in selected if tool.name in readonly]


async def _mount(bundle: AgentBundle, tools: list) -> AgentBundle:
    for tool in tools:
        await bundle.agent.toolkit.add_tool(tool)
    apply_run_params(bundle.agent)
    return bundle


async def build_bound_agent(
    binding: RoleBinding,
    *,
    observer: ObservationMiddleware | None = None,
    controls: list | None = None,
    kind: str = "ui_automation",
    readonly: bool = False,
    capture_messages: bool = False,
) -> tuple[AgentBundle, ObservationMiddleware]:
    watcher = (
        observer
        if observer is not None
        else ObservationMiddleware(capture_messages=capture_messages)
    )
    model = build_agent_model(
        provider=binding.provider,
        credential_type=binding.credential_type,
        api_key_env=binding.api_key_env,
        model_name=binding.model_name,
        base_url=binding.base_url,
        connection=dict(binding.connection or {}),
        model_class=binding.model_class,
        input_types=list(binding.input_types),
        parameters=dict(binding.parameters or {}),
        model_config_id=binding.model_config_id,
    )
    bundle = create_agent(
        binding.run_name,
        system_prompt=binding.system_prompt,
        model=model,
        api_key_env=binding.api_key_env,
        observers=[watcher, *list(controls or [])],
    )
    tools = (
        _readonly_intersection(binding.tools)
        if readonly
        else select_tools(list(binding.tools), kind=kind)
    )
    return await _mount(bundle, tools), watcher


async def build_bound_roles(
    executor: RoleBinding,
    verifier: RoleBinding,
    *,
    observer: ObservationMiddleware | None = None,
    controls: list | None = None,
    kind: str = "ui_automation",
    capture_messages: bool = False,
) -> SopRoles:
    executor_bundle, watcher = await build_bound_agent(
        executor,
        observer=observer,
        controls=controls,
        kind=kind,
        capture_messages=capture_messages,
    )
    verifier_bundle, _ = await build_bound_agent(
        verifier,
        observer=watcher,
        controls=controls,
        kind=kind,
        readonly=True,
        capture_messages=capture_messages,
    )
    return SopRoles(executor=executor_bundle, verifier=verifier_bundle, observer=watcher)
