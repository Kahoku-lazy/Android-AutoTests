from __future__ import annotations

import http.client
import json
import ssl
import urllib.error
import urllib.parse
import urllib.request

from typing import Any

import certifi

__all__ = [
    "DEFAULT_PROTOCOL",
    "PROTOCOL_LABELS",
    "ModelListingError",
    "list_available_models",
    "normalize_base_url",
    "validate_protocol",
]

DEFAULT_PROTOCOL = "openai_compatible"
PROTOCOL_LABELS = {
    "openai_compatible": "OpenAI 兼容",
    "dashscope": "DashScope",
    "deepseek": "DeepSeek",
    "anthropic": "Anthropic",
    "gemini": "Gemini",
    "ollama": "Ollama",
}

_TIMEOUT_SECONDS = 12
_MAX_RESPONSE_BYTES = 8 * 1024 * 1024
_MAX_PAGES = 100


class ModelListingError(ValueError):
    """模型列表接口不可用，或返回内容无法解析。"""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_protocol(value: str) -> str:
    protocol = str(value or DEFAULT_PROTOCOL).strip()
    if protocol not in PROTOCOL_LABELS:
        raise ModelListingError("不支持的 API 协议")
    return protocol


def normalize_base_url(value: str) -> str:
    text = str(value or "").strip().rstrip("/")
    if not text:
        raise ModelListingError("请填写 API 地址")
    parts = urllib.parse.urlsplit(text)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ModelListingError("API 地址必须是 http:// 或 https:// 地址")
    if parts.username or parts.password:
        raise ModelListingError("API 地址不能包含用户名或密码")
    if parts.query or parts.fragment:
        raise ModelListingError("API 地址不能包含查询参数或锚点")
    return text


def _get_json(url: str, headers: dict[str, str]) -> Any:
    request = urllib.request.Request(
        url,
        headers={"Accept": "application/json", **headers},
    )
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    opener = urllib.request.build_opener(
        _NoRedirect,
        urllib.request.HTTPSHandler(context=context),
    )
    try:
        with opener.open(request, timeout=_TIMEOUT_SECONDS) as response:
            raw = response.read(_MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        code = exc.code
        if code in {401, 403}:
            raise ModelListingError("鉴权失败，请检查 API 密钥") from exc
        if code == 404:
            raise ModelListingError("该 API 未提供模型列表接口") from exc
        raise ModelListingError(f"获取模型失败（HTTP {code}）") from exc
    except (OSError, http.client.HTTPException, TimeoutError) as exc:
        raise ModelListingError("连接 API 失败，请检查 API 地址或网络") from exc
    if len(raw) > _MAX_RESPONSE_BYTES:
        raise ModelListingError("模型列表响应过大")
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ModelListingError("API 返回的模型列表格式不正确") from exc


def _text(item: dict, *keys: str) -> str:
    for key in keys:
        value = item.get(key)
        if value is not None:
            text = str(value).strip()
            if text:
                return text
    return ""


def _normalise_items(
    items: list,
    *,
    id_keys: tuple[str, ...],
    display_keys: tuple[str, ...] = (),
    owner_keys: tuple[str, ...] = (),
) -> list[dict]:
    result: list[dict] = []
    seen: set[str] = set()
    used = set(id_keys) | set(display_keys) | set(owner_keys)
    for item in items:
        if not isinstance(item, dict):
            continue
        model_id = _text(item, *id_keys)
        if not model_id or model_id in seen:
            continue
        if len(model_id) > 191:
            raise ModelListingError("API 返回的模型标识过长")
        seen.add(model_id)
        display_name = _text(item, *display_keys)[:191]
        owned_by = _text(item, *owner_keys)[:128]
        metadata = {key: value for key, value in item.items() if key not in used}
        result.append(
            {
                "model_id": model_id,
                "display_name": display_name,
                "owned_by": owned_by,
                "metadata": metadata,
            }
        )
    return result


def _openai_models(base_url: str, api_key: str) -> list[dict]:
    endpoint = base_url if base_url.endswith("/models") else f"{base_url}/models"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    payload = _get_json(endpoint, headers)
    items = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        raise ModelListingError("API 返回的模型列表格式不正确")
    return _normalise_items(
        items,
        id_keys=("id",),
        display_keys=("display_name", "name"),
        owner_keys=("owned_by",),
    )


def _anthropic_models(base_url: str, api_key: str) -> list[dict]:
    if base_url.endswith("/v1/models"):
        endpoint = base_url
    elif base_url.endswith("/v1"):
        endpoint = f"{base_url}/models"
    else:
        endpoint = f"{base_url}/v1/models"
    headers = {"anthropic-version": "2023-06-01"}
    if api_key:
        headers["x-api-key"] = api_key
    result: list[dict] = []
    after_id = ""
    for _ in range(_MAX_PAGES):
        query: dict[str, str] = {"limit": "1000"}
        if after_id:
            query["after_id"] = after_id
        payload = _get_json(f"{endpoint}?{urllib.parse.urlencode(query)}", headers)
        items = payload.get("data") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            raise ModelListingError("API 返回的模型列表格式不正确")
        result.extend(
            _normalise_items(
                items,
                id_keys=("id",),
                display_keys=("display_name", "name"),
            )
        )
        if not payload.get("has_more"):
            break
        next_id = str(payload.get("last_id") or "").strip()
        if not next_id or next_id == after_id:
            break
        after_id = next_id
    return result


def _gemini_models(base_url: str, api_key: str) -> list[dict]:
    if base_url.endswith("/v1beta/models"):
        endpoint = base_url
    elif base_url.endswith("/v1beta"):
        endpoint = f"{base_url}/models"
    else:
        endpoint = f"{base_url}/v1beta/models"
    headers = {"x-goog-api-key": api_key} if api_key else {}
    result: list[dict] = []
    page_token = ""
    for _ in range(_MAX_PAGES):
        query = {"pageToken": page_token} if page_token else {}
        suffix = f"?{urllib.parse.urlencode(query)}" if query else ""
        payload = _get_json(f"{endpoint}{suffix}", headers)
        items = payload.get("models") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            raise ModelListingError("API 返回的模型列表格式不正确")
        normalized_items: list = []
        for item in items:
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                name = item["name"].strip()
                if name.startswith("models/"):
                    item = {**item, "name": name[len("models/") :]}
            normalized_items.append(item)
        result.extend(
            _normalise_items(
                normalized_items,
                id_keys=("name",),
                display_keys=("displayName",),
            )
        )
        if not isinstance(payload, dict):
            break
        next_token = str(payload.get("nextPageToken") or "").strip()
        if not next_token or next_token == page_token:
            break
        page_token = next_token
    return result


def _ollama_models(base_url: str, api_key: str) -> list[dict]:
    endpoint = base_url if base_url.endswith("/api/tags") else f"{base_url}/api/tags"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    payload = _get_json(endpoint, headers)
    items = payload.get("models") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        raise ModelListingError("API 返回的模型列表格式不正确")
    return _normalise_items(
        items,
        id_keys=("model", "name"),
        display_keys=("name",),
    )


_LISTERS = {
    "openai_compatible": _openai_models,
    "dashscope": _openai_models,
    "deepseek": _openai_models,
    "anthropic": _anthropic_models,
    "gemini": _gemini_models,
    "ollama": _ollama_models,
}


def list_available_models(api_protocol: str, base_url: str, api_key: str) -> list[dict]:
    protocol = validate_protocol(api_protocol)
    normalized_url = normalize_base_url(base_url)
    return _LISTERS[protocol](normalized_url, str(api_key or "").strip())
