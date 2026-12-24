from __future__ import annotations

import http.client
import json
import ssl
import urllib.request

from urllib.parse import urlsplit

import certifi

from engines.ae_harness.agents.models import load_secret

from .catalog import models_url

__all__ = ["discover_models"]

_TIMEOUT_SECONDS = 8


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def discover_models(api_key_env: str, base_url: str = "", *, api_key: str | None = None) -> dict:
    key_env = str(api_key_env or "").strip()
    if api_key is None and not key_env:
        raise ValueError("缺少密钥环境变量名")
    url = models_url(base_url)
    if not url:
        return {"models": [], "source": "manual", "reason": "模型加载失败：请先填写 API 地址"}
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        return {"models": [], "source": "manual", "reason": "模型加载失败：API 地址不合法"}

    secret = str(api_key) if api_key is not None else load_secret(key_env)
    if api_key is None and not secret:
        return {
            "models": [],
            "source": "manual",
            "reason": f"模型加载失败：环境变量 {key_env} 未配置",
        }

    headers = {"Authorization": f"Bearer {secret}"} if secret else {}
    request = urllib.request.Request(url, headers=headers)
    try:
        context = ssl.create_default_context()
        context.load_verify_locations(cafile=certifi.where())
        opener = urllib.request.build_opener(
            _NoRedirect, urllib.request.HTTPSHandler(context=context)
        )
        with opener.open(request, timeout=_TIMEOUT_SECONDS) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (OSError, ValueError, http.client.HTTPException):
        return {"models": [], "source": "manual", "reason": "模型加载失败"}
    if not isinstance(payload, dict):
        return {"models": [], "source": "manual", "reason": "模型加载失败"}

    raw_items = payload.get("data")
    if raw_items is None:
        raw_items = []
    if not isinstance(raw_items, list):
        return {"models": [], "source": "manual", "reason": "模型加载失败"}
    names = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        model_id = str(item.get("id") or "").strip()
        if model_id and model_id not in names:
            names.append(model_id)
    if not names:
        return {"models": [], "source": "manual", "reason": "模型列表为空"}
    return {"models": names, "source": "remote", "reason": ""}
