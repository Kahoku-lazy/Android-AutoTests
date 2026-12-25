from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from agentscope.credential import CredentialFactory
from agentscope.formatter import (
    AnthropicMultiAgentFormatter,
    DashScopeMultiAgentFormatter,
    DeepSeekMultiAgentFormatter,
    GeminiMultiAgentFormatter,
    MiniMaxMultiAgentFormatter,
    MoonshotMultiAgentFormatter,
    OllamaMultiAgentFormatter,
    OpenAIChatFormatter,
    OpenAIResponseMultiAgentFormatter,
    VolcengineMultiAgentFormatter,
    XAIMultiAgentFormatter,
)
from agentscope.message import Msg
from agentscope.model import DeepSeekChatModel, OpenAIChatModel
from agentscope.tool import ToolChoice

from .env import load_secret

__all__ = [
    "CreatedModelInstance",
    "DeepSeekToolChoiceChatModel",
    "OpenAIGatewayChatModel",
    "OpenAIGatewayFormatter",
    "ThinkingToolChoiceGuard",
    "build_model_instance",
    "is_thinking_tool_choice_rejection",
    "load_secret",
]

_KIND_GETTER = {
    "chat": "get_chat_model_classes",
    "tts": "get_tts_model_classes",
    "asr": "get_asr_model_classes",
    "embedding": "get_embedding_model_class",
    "realtime": "get_realtime_model_classes",
}

_THINKING_TOOL_CHOICE = "Thinking mode does not support this tool_choice"
_STRUCTURED_TOOL = "GenerateStructuredOutput"

_FORMATTER_BY_CLASS = {
    "dashscope_chat": DashScopeMultiAgentFormatter,
    "deepseek_chat": DeepSeekMultiAgentFormatter,
    "anthropic_chat": AnthropicMultiAgentFormatter,
    "gemini_chat": GeminiMultiAgentFormatter,
    "minimax_chat": MiniMaxMultiAgentFormatter,
    "moonshot_chat": MoonshotMultiAgentFormatter,
    "ollama_chat": OllamaMultiAgentFormatter,
    "volcengine_chat": VolcengineMultiAgentFormatter,
    "xai_chat": XAIMultiAgentFormatter,
    "openai_response": OpenAIResponseMultiAgentFormatter,
}


@dataclass(frozen=True)
class CreatedModelInstance:
    model: Any
    api_key_env: str


class OpenAIGatewayFormatter(OpenAIChatFormatter):
    async def format(self, msgs: list[Msg]) -> list[dict]:
        formatted = await super().format(msgs)
        for item in formatted:
            if item.get("role") not in {"user", "tool"}:
                item.pop("name", None)
        return formatted


_FORMATTER_BY_NAME = {
    "DeepSeekMultiAgentFormatter": DeepSeekMultiAgentFormatter,
    "OpenAIGatewayFormatter": OpenAIGatewayFormatter,
    "DashScopeMultiAgentFormatter": DashScopeMultiAgentFormatter,
}


def is_thinking_tool_choice_rejection(exc: Exception) -> bool:
    return _THINKING_TOOL_CHOICE in str(exc)


def _can_retry(tool_choice: ToolChoice | None) -> bool:
    if tool_choice is None or tool_choice.mode == "auto":
        return False
    return True


def _forced_name(tool_choice: ToolChoice | None) -> str | None:
    if tool_choice is None:
        return None
    mode = tool_choice.mode
    if mode in {"auto", "none", "required"}:
        return None
    return str(mode)


def _disable_thinking(kwargs: dict) -> dict:
    extra = dict(kwargs.get("extra_body") or {})
    thinking = dict(extra.get("thinking") or {})
    thinking["type"] = "disabled"
    extra["thinking"] = thinking
    return {**kwargs, "extra_body": extra}


def _only_structured(tools: list[dict] | None) -> list[dict]:
    for tool in tools or []:
        function = tool.get("function") or {}
        if function.get("name") == _STRUCTURED_TOOL or tool.get("name") == _STRUCTURED_TOOL:
            return [tool]
    return [
        {
            "type": "function",
            "function": {"name": _STRUCTURED_TOOL, "parameters": {"type": "object"}},
        }
    ]


class ThinkingToolChoiceGuard:
    async def _call_api(
        self,
        model_name: str,
        messages: list[Msg],
        tools: list[dict] | None = None,
        tool_choice: ToolChoice | None = None,
        **generate_kwargs,
    ):
        try:
            return await super()._call_api(
                model_name, messages, tools, tool_choice, **generate_kwargs
            )
        except Exception as exc:
            if not is_thinking_tool_choice_rejection(exc) or not _can_retry(tool_choice):
                raise
            quiet = _disable_thinking(generate_kwargs)
            try:
                return await super()._call_api(model_name, messages, tools, tool_choice, **quiet)
            except Exception as second:
                if (
                    not is_thinking_tool_choice_rejection(second)
                    or _forced_name(tool_choice) != _STRUCTURED_TOOL
                ):
                    raise
                return await super()._call_api(
                    model_name,
                    messages,
                    _only_structured(tools),
                    ToolChoice(mode="auto"),
                    **quiet,
                )


class OpenAIGatewayChatModel(ThinkingToolChoiceGuard, OpenAIChatModel):
    def _get_disable_thinking_kwargs(self) -> dict:
        return {"extra_body": {"thinking": {"type": "disabled"}}}


class DeepSeekToolChoiceChatModel(ThinkingToolChoiceGuard, DeepSeekChatModel):
    pass


def _input_types(model_cls: type, model_name: str) -> list[str]:
    try:
        cards = model_cls.list_models()
    except Exception:
        return []
    for card in cards or []:
        if str(getattr(card, "name", "")) == model_name:
            return [str(item) for item in getattr(card, "input_types", []) or []]
    return []


def _formatter_types(model_cls: type, model_name: str, declared: list[str] | None) -> list[str]:
    return list(declared or []) or _input_types(model_cls, model_name) or ["text/plain"]


def _parameters(model_cls: type, voice: str = ""):
    params_cls = getattr(model_cls, "Parameters", None)
    if not voice or params_cls is None:
        return None
    fields = getattr(params_cls, "model_fields", {}) or {}
    if "voice" not in fields:
        return None
    return params_cls(voice=voice)


def _credential_type(spec: dict) -> str:
    explicit = str(spec.get("credential_type") or "").strip()
    if explicit:
        return explicit
    provider = str(spec.get("provider") or "").strip()
    if provider.endswith("_credential"):
        return provider
    if not provider:
        raise ValueError("缺少模型 provider")
    return f"{provider}_credential"


def _credential(credential_type: str, api_key_env: str, spec: dict, environ=None):
    credential_cls = CredentialFactory.get_credential_class(credential_type)
    if credential_cls is None:
        raise ValueError(f"不支持的凭证类型 {credential_type!r}")
    connection = dict(spec.get("connection") or {})
    base_url = str(spec.get("base_url") or connection.get("base_url") or "")
    if base_url and "base_url" not in connection and "host" not in connection:
        connection["base_url"] = base_url
    payload = {"type": credential_type, **connection}
    fields = getattr(credential_cls, "model_fields", {}) or {}
    if "api_key" in fields:
        api_key = load_secret(str(api_key_env or ""), environ)
        if not api_key:
            raise ValueError(f"没有配置密钥 {api_key_env}")
        payload["api_key"] = api_key
    return CredentialFactory.from_dict(payload)


def _model_classes(credential, provider: str, model_kind: str):
    getter_name = _KIND_GETTER.get(model_kind)
    getter = getattr(credential, getter_name or "", None)
    if getter is None:
        raise ValueError(f"{provider} 不支持 {model_kind} 模型")
    try:
        found = getter()
    except Exception as exc:  # noqa: BLE001 - 凭证实现差异按不支持处理
        raise ValueError(str(exc)) from exc
    if found is None:
        return []
    if isinstance(found, (list, tuple, set)):
        return list(found)
    return [found]


def _select_class(classes: list, model_class: str):
    if model_class:
        filtered = [item for item in classes if getattr(item, "type", "") == model_class]
        if not filtered:
            raise ValueError(f"没有实现 {model_class!r}")
        selected = filtered[0]
    else:
        if not classes:
            raise ValueError("没有可用实现")
        selected = classes[0]
    if getattr(selected, "type", "") == "openai_chat":
        return OpenAIGatewayChatModel
    if getattr(selected, "type", "") == "deepseek_chat":
        return DeepSeekToolChoiceChatModel
    return selected


def _chat_formatter(model_cls, model_name: str, input_types: list[str] | None):
    class_type = str(getattr(model_cls, "type", "") or "")
    if class_type == "openai_chat":
        return OpenAIGatewayFormatter(
            input_types=_formatter_types(model_cls, model_name, input_types)
        )
    formatter_cls = _FORMATTER_BY_CLASS.get(class_type)
    if formatter_cls is None:
        return None
    return formatter_cls(input_types=_formatter_types(model_cls, model_name, input_types))


def _named_formatter(formatter: str, model_cls, model_name: str, input_types: list[str] | None):
    formatter_cls = _FORMATTER_BY_NAME.get(formatter)
    if formatter_cls is None:
        raise ValueError(f"不支持的格式器 {formatter!r}")
    return formatter_cls(input_types=_formatter_types(model_cls, model_name, input_types))


def _instantiate(
    model_cls,
    credential,
    model_name: str,
    model_kind: str,
    *,
    dimensions: int | None,
    voice: str,
    input_types: list[str] | None,
    stream: bool,
    max_retries: int,
    formatter: str = "",
):
    params = _parameters(model_cls, voice)
    if model_kind == "chat":
        kwargs = {
            "credential": credential,
            "model": model_name,
            "parameters": params,
            "stream": stream,
            "max_retries": max_retries,
        }
        chosen_formatter = (
            _named_formatter(formatter, model_cls, model_name, input_types)
            if formatter
            else _chat_formatter(model_cls, model_name, input_types)
        )
        if chosen_formatter is not None:
            kwargs["formatter"] = chosen_formatter
        return model_cls(**kwargs)
    if model_kind == "embedding":
        if dimensions is None:
            raise ValueError("向量维度缺失")
        return model_cls(
            credential=credential,
            model=model_name,
            dimensions=int(dimensions),
            parameters=params,
        )
    return model_cls(credential=credential, model=model_name, parameters=params)


def build_model_instance(spec: dict, *, environ=None) -> CreatedModelInstance:
    kind = str(spec.get("model_kind") or "chat")
    credential_type = _credential_type(spec)
    provider = str(spec.get("provider") or "").strip() or credential_type.removesuffix(
        "_credential"
    )
    api_key_env = str(spec.get("api_key_env") or "")
    credential = _credential(credential_type, api_key_env, spec, environ)
    classes = _model_classes(credential, provider, kind)
    model_cls = _select_class(classes, str(spec.get("model_class") or ""))
    model = _instantiate(
        model_cls,
        credential,
        str(spec.get("model_name") or ""),
        kind,
        dimensions=spec.get("dimensions"),
        voice=str(spec.get("voice") or ""),
        input_types=spec.get("input_types"),
        stream=bool(spec.get("stream", True)),
        max_retries=int(spec.get("max_retries", 1)),
        formatter=str(spec.get("formatter") or ""),
    )
    return CreatedModelInstance(model=model, api_key_env=api_key_env)
