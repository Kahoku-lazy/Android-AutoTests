from __future__ import annotations

from . import credentials

__all__ = ["validate_parameters"]


def validate_parameters(
    credential_type: str,
    model_class: str,
    model_kind: str,
    parameters: dict,
) -> dict:
    if not isinstance(parameters, dict):
        raise ValueError("模型参数必须是对象")
    if not parameters:
        return {}
    classes = credentials.model_classes(credential_type, model_kind or "chat")
    if model_class:
        classes = [item for item in classes if getattr(item, "type", "") == model_class]
    if not classes:
        raise ValueError(f"该凭证没有可用的 {model_kind} 实现")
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
