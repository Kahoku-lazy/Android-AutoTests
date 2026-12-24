from __future__ import annotations

from urllib.parse import urlsplit

from engines.backend_bridge.models import discover_models

from . import credentials


def _guess_model_kind(name: str) -> str:
    lower = str(name or "").lower()
    if any(
        token in lower
        for token in ("embedding", "embed-", "-embed", "bge-", "e5-", "text-similarity")
    ):
        return "embedding"
    if any(
        token in lower for token in ("whisper", "transcribe", "asr", "paraformer", "sensevoice")
    ):
        return "asr"
    if any(token in lower for token in ("tts", "cosyvoice", "speech-")):
        return "tts"
    if any(token in lower for token in ("realtime", "-live", "live-", "omni")):
        return "realtime"
    return "chat"


def _card_item(name: str, card: dict | None) -> dict:
    source = card or {}
    return {
        "name": name,
        "model_class": str(source.get("model_class") or ""),
        "context_size": source.get("context_size"),
        "input_types": list(source.get("input_types") or []),
        "dimensions": source.get("dimensions"),
        "label": str(source.get("label") or ""),
    }


def discover_models_for_kind(
    credential_type: str, base_url: str, api_key: str, model_kind: str
) -> dict:
    credential = str(credential_type or "").strip()
    kind = str(model_kind or "").strip()
    if kind not in credentials.QUICK_MODEL_KINDS:
        raise ValueError("快速新建目前只支持聊天与向量模型")
    kinds = credentials.credential_kinds(credential)
    if kind not in kinds:
        raise ValueError(f"{credential} 不支持 {kind} 模型")
    if credential not in credentials.QUICK_CREDENTIAL_TYPES[kind]:
        raise ValueError("当前只支持 DeepSeek、DashScope 与 OpenAI 兼容协议")
    if credentials.api_key_required(credential) and not str(api_key or "").strip():
        raise ValueError("该 API 协议需要填写 API Key")
    address_field = credentials.credential_address_field(credential)
    text_url = str(base_url or "").strip()
    if address_field:
        if not text_url:
            raise ValueError("请先填写 API 地址")
        parts = urlsplit(text_url)
        if parts.scheme not in {"http", "https"} or not parts.netloc:
            raise ValueError("API 地址必须是 http:// 或 https:// 地址")
    else:
        raise ValueError("该 API 协议不支持按地址获取模型，请手动添加模型")

    found = discover_models("", text_url, api_key=str(api_key or ""))
    if found.get("reason"):
        return {"models": [], "items": [], "source": "manual", "reason": found["reason"]}

    cards = credentials.model_cards_by_name(credential, kind)
    names: list[str] = []
    for raw in found.get("models") or []:
        name = str(raw or "").strip()
        if not name or name in names:
            continue
        if name in cards or _guess_model_kind(name) == kind:
            names.append(name)
    items = [_card_item(name, cards.get(name)) for name in names]
    if not names:
        return {
            "models": [],
            "items": [],
            "source": "manual",
            "reason": "端点未返回当前类型的模型，可手动添加模型 ID",
        }
    return {
        "models": names,
        "items": items,
        "source": str(found.get("source") or "remote"),
        "reason": "",
    }
