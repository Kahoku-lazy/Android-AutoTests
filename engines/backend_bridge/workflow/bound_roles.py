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
from engines.backend_bridge.skills.registry import list_skills
from engines.backend_bridge.workflow.roles import SopRoles

__all__ = ["RoleBinding", "binding_attribution", "build_bound_roles"]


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
    billing_provider: str = ""
    tools: tuple[dict, ...] = ()
    skills: tuple[str, ...] = ()
    include_admin_skills: bool = False


def binding_attribution(binding: RoleBinding) -> dict:
    return {
        "model_config_id": binding.model_config_id,
        "billing_provider": binding.billing_provider,
    }


def _readonly_intersection(selections: tuple[dict, ...] | list[dict]) -> list:
    selected = select_tools(list(selections))
    readonly = {tool.name for tool in build_adb_readonly_tools()}
    return [tool for tool in selected if tool.name in readonly]


async def _mount(bundle: AgentBundle, tools: list) -> AgentBundle:
    for tool in tools:
        await bundle.agent.toolkit.add_tool(tool)
    apply_run_params(bundle.agent)
    return bundle


def _skill_dirs(names: tuple[str, ...], include_admin: bool) -> list[str]:
    wanted = [str(item) for item in names or ()]
    if not wanted:
        return []
    known = {skill.name: skill for skill in list_skills(include_admin=include_admin)}
    return [known[name].dir for name in wanted if name in known]


async def build_bound_agent(
    binding: RoleBinding,
    *,
    observer: ObservationMiddleware | None = None,
    controls: list | None = None,
    kind: str = "ui_automation",
    readonly: bool = False,
    capture_messages: bool = False,
    cache: dict | None = None,
) -> tuple[AgentBundle, ObservationMiddleware]:
    watcher = (
        observer
        if observer is not None
        else ObservationMiddleware(capture_messages=capture_messages)
    )
    model_key = ("model", id(binding))
    if cache is not None and model_key in cache:
        model = cache[model_key]
    else:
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
        if cache is not None:
            cache[model_key] = model
    skills_key = ("skills", binding.skills, binding.include_admin_skills)
    if cache is not None and skills_key in cache:
        skill_dirs = cache[skills_key]
    else:
        skill_dirs = _skill_dirs(binding.skills, binding.include_admin_skills)
        if cache is not None:
            cache[skills_key] = skill_dirs
    bundle = create_agent(
        binding.run_name,
        system_prompt=binding.system_prompt,
        model=model,
        api_key_env=binding.api_key_env,
        observers=[watcher, *list(controls or [])],
        skills_or_loaders=skill_dirs or None,
    )
    tools_key = ("tools", id(binding), readonly, kind)
    if cache is not None and tools_key in cache:
        tools = cache[tools_key]
    else:
        tools = (
            _readonly_intersection(binding.tools)
            if readonly
            else select_tools(list(binding.tools), kind=kind)
        )
        if cache is not None:
            cache[tools_key] = tools
    return await _mount(bundle, tools), watcher


async def build_bound_roles(
    executor: RoleBinding,
    verifier: RoleBinding,
    *,
    observer: ObservationMiddleware | None = None,
    controls: list | None = None,
    kind: str = "ui_automation",
    capture_messages: bool = False,
    cache: dict | None = None,
) -> SopRoles:
    executor_bundle, watcher = await build_bound_agent(
        executor,
        observer=observer,
        controls=controls,
        kind=kind,
        capture_messages=capture_messages,
        cache=cache,
    )
    verifier_bundle, _ = await build_bound_agent(
        verifier,
        observer=watcher,
        controls=controls,
        kind=kind,
        readonly=True,
        capture_messages=capture_messages,
        cache=cache,
    )
    return SopRoles(executor=executor_bundle, verifier=verifier_bundle, observer=watcher)
