from __future__ import annotations

from dataclasses import dataclass

from agentscope.agent import Agent
from agentscope.model import ChatModelBase
from agentscope.tool import Toolkit

from .models import build_model

__all__ = ["AgentBundle", "build_agent_model", "create_agent"]


@dataclass(frozen=True)
class AgentBundle:
    agent: Agent
    api_key_env: str


def build_agent_model(
    *,
    provider: str,
    api_key_env: str,
    model_name: str,
    base_url: str = "",
    stream: bool = True,
    input_types: list[str] | None = None,
    model_config_id: int | None = None,
    model_class: str = "",
    formatter: str = "",
    credential_type: str = "",
    connection: dict | None = None,
    parameters: dict | None = None,
):
    if not model_name or not (provider or credential_type):
        raise ValueError("新建 Agent 必须传入 provider/credential_type 与 model_name")
    return build_model(
        {
            "model_kind": "chat",
            "provider": provider,
            "credential_type": credential_type,
            "api_key_env": api_key_env,
            "model_name": model_name,
            "base_url": base_url,
            "connection": dict(connection or {}),
            "model_class": model_class,
            "formatter": formatter,
            "stream": stream,
            "input_types": input_types,
            "model_config_id": model_config_id,
            "parameters": dict(parameters or {}),
        }
    )


def create_agent(
    name: str,
    system_prompt: str,
    *,
    model: ChatModelBase,
    api_key_env: str,
    observers: list | None = None,
    skills_or_loaders: list | None = None,
) -> AgentBundle:
    text = system_prompt.strip()
    if not text:
        raise ValueError("system_prompt 不能为空")
    from ..middleware.usage_monitor import UsageMonitorMiddleware, usage_monitor_enabled

    middlewares = list(observers or [])
    if usage_monitor_enabled():
        middlewares.insert(0, UsageMonitorMiddleware())
    toolkit = Toolkit(skills_or_loaders=list(skills_or_loaders)) if skills_or_loaders else None
    return AgentBundle(
        agent=Agent(
            name=name,
            system_prompt=text,
            model=model,
            toolkit=toolkit,
            middlewares=middlewares,
        ),
        api_key_env=api_key_env,
    )
