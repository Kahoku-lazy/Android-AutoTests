from __future__ import annotations

from agentscope.credential import CredentialFactory

__all__ = ["validate_parameters"]

_KIND_GETTER = {
    "chat": "get_chat_model_classes",
    "tts": "get_tts_model_classes",
    "asr": "get_asr_model_classes",
    "embedding": "get_embedding_model_class",
    "realtime": "get_realtime_model_classes",
}


def _model_classes(credential, model_kind: str):
    getter_name = _KIND_GETTER.get(model_kind)
    if getter_name is None:
        return []
    getter = getattr(credential, getter_name, None)
    if getter is None:
        return []
    try:
        found = getter()
    except Exception as exc:  # noqa: BLE001 - 第三方凭证实现差异，按不支持处理
        raise ValueError(str(exc)) from exc
    if found is None:
        return []
    if isinstance(found, (list, tuple, set)):
        return list(found)
    return [found]


def validate_parameters(
    provider: str,
    model_class: str,
    model_kind: str,
    parameters: dict,
) -> dict:
    if not isinstance(parameters, dict):
        raise ValueError("模型参数必须是对象")
    if not parameters:
        return {}
    try:
        credential = CredentialFactory.from_dict(
            {"type": f"{provider}_credential", "api_key": "validation", "base_url": ""}
        )
    except Exception as exc:  # noqa: BLE001 - 未知 provider 由 serializer 另行拦截
        raise ValueError(str(exc)) from exc
    classes = _model_classes(credential, model_kind or "chat")
    if model_class:
        classes = [item for item in classes if getattr(item, "type", "") == model_class]
    if not classes:
        raise ValueError(f"{provider} 没有可用的 {model_kind} 实现")
    params_cls = getattr(classes[0], "Parameters", None)
    if params_cls is None:
        return dict(parameters)
    allowed = set(getattr(params_cls, "model_fields", {}) or {})
    unknown = sorted(key for key in parameters if key not in allowed)
    if unknown:
        names = "、".join(unknown)
        raise ValueError(f"该模型不支持参数：{names}")
    try:
        validated = params_cls.model_validate(parameters)
    except Exception as exc:  # noqa: BLE001 - pydantic 校验信息直接透出
        raise ValueError(str(exc)) from exc
    return validated.model_dump(exclude_unset=True, mode="json")
