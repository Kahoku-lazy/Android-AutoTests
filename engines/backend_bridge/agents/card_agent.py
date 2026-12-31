from __future__ import annotations

from collections.abc import Mapping

from engines.ae_harness.agents.creator import AgentBundle, build_agent_model, create_agent
from engines.backend_bridge.agents.skill_tools import build_skill_tools
from engines.backend_bridge.agents.tool_selection import select_tools
from engines.backend_bridge.skills.registry import SkillSpec, list_skills

__all__ = ["build_card_agent"]


def _selected_skills(names: list[str] | None, *, is_admin: bool) -> list[SkillSpec]:
    wanted = [str(item) for item in (names or [])]
    if not wanted:
        return []
    known = {skill.name: skill for skill in list_skills(include_admin=is_admin)}
    return [known[name] for name in wanted if name in known]


async def build_card_agent(
    *,
    name: str,
    provider: str,
    api_key_env: str,
    model_name: str,
    base_url: str = "",
    credential_type: str = "",
    connection: dict | None = None,
    model_class: str = "",
    formatter: str = "",
    input_types: list[str] | None = None,
    model_config_id: int | None = None,
    system_prompt: str = "",
    tools: list[dict] | None = None,
    skills: list[str] | None = None,
    is_admin: bool = False,
    ports: Mapping[str, object] | None = None,
    observers: list | None = None,
    parameters: dict | None = None,
) -> AgentBundle:
    chosen = _selected_skills(skills, is_admin=is_admin)
    model = build_agent_model(
        provider=provider,
        credential_type=credential_type,
        api_key_env=api_key_env,
        model_name=model_name,
        base_url=base_url,
        connection=dict(connection or {}),
        model_class=model_class,
        formatter=formatter,
        input_types=input_types,
        model_config_id=model_config_id,
        parameters=parameters,
    )
    bundle = create_agent(
        name,
        system_prompt=system_prompt,
        model=model,
        api_key_env=api_key_env,
        observers=list(observers or []),
        skills_or_loaders=[skill.dir for skill in chosen],
    )
    mounted: set[str] = set()
    for tool in select_tools(tools):
        await bundle.agent.toolkit.add_tool(tool)
        mounted.add(tool.name)
    for tool in build_skill_tools(chosen, ports):
        if tool.name in mounted:
            continue
        await bundle.agent.toolkit.add_tool(tool)
        mounted.add(tool.name)
    return bundle
