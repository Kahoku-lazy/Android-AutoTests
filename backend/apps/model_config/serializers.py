from rest_framework import serializers

from .services.params import validate_parameters

MODEL_KIND_CHOICES = ["chat", "tts", "asr", "realtime", "embedding"]


def _valid_http_url(value, schemes: set[str] | None = None) -> str:
    from urllib.parse import urlparse

    url = str(value or "").strip()
    if not url:
        raise serializers.ValidationError("API 地址不能为空")
    parsed = urlparse(url)
    allowed = schemes or {"http", "https"}
    if parsed.scheme not in allowed or not parsed.netloc:
        names = "、".join(sorted(allowed))
        raise serializers.ValidationError(f"API 地址必须是 {names} 链接")
    return url


class ModelDiscoverSerializer(serializers.Serializer):
    provider = serializers.ChoiceField(choices=["deepseek", "dashscope", "openai"])
    api_key_env = serializers.ChoiceField(
        choices=["DEEPSEEK_API_KEY", "DASHSCOPE_API_KEY", "OPENAI_API_KEY"]
    )
    base_url = serializers.CharField(max_length=500, required=False, allow_blank=True)

    def validate(self, attrs):
        from engines.backend_bridge.models.catalog import expected_key

        try:
            expected = expected_key(attrs["provider"])
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        if attrs["api_key_env"] != expected:
            raise serializers.ValidationError("厂商与密钥环境变量不匹配")
        if attrs.get("base_url"):
            attrs["base_url"] = _valid_http_url(attrs["base_url"])
        return attrs


class ModelConfigSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    provider = serializers.ChoiceField(choices=["deepseek", "dashscope", "openai"])
    model_class = serializers.CharField(required=False, allow_blank=True, max_length=40)
    model_kind = serializers.ChoiceField(choices=MODEL_KIND_CHOICES, default="chat")
    parameters = serializers.JSONField(required=False)
    input_types = serializers.ListField(
        child=serializers.CharField(max_length=40), required=False, allow_null=True
    )
    context_size = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    enabled = serializers.BooleanField(required=False)
    voice = serializers.CharField(required=False, allow_blank=True, max_length=64)
    dimensions = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    api_key_env = serializers.ChoiceField(
        choices=["DEEPSEEK_API_KEY", "DASHSCOPE_API_KEY", "OPENAI_API_KEY"]
    )
    base_url = serializers.CharField(max_length=500, required=False, allow_blank=True)
    model_name = serializers.CharField(required=False, allow_blank=True, max_length=100)

    def validate(self, attrs):
        existing = self.context.get("existing")
        provider = attrs.get("provider") or getattr(existing, "provider", None)
        key = attrs.get("api_key_env") or getattr(existing, "api_key_env", None)
        if provider and key:
            from engines.backend_bridge.models.catalog import expected_key

            try:
                expected = expected_key(provider)
            except ValueError as exc:
                raise serializers.ValidationError(str(exc)) from exc
            if key != expected:
                raise serializers.ValidationError("厂商与密钥环境变量不匹配")
        kind = attrs.get("model_kind") or getattr(existing, "model_kind", None) or "chat"
        if kind == "embedding":
            dims = (
                attrs["dimensions"]
                if "dimensions" in attrs
                else getattr(existing, "dimensions", None)
            )
            if not dims:
                raise serializers.ValidationError("向量维度必须是正整数")
            attrs["base_url"] = ""
            attrs["voice"] = ""
        if kind in {"chat", "realtime"} and ("base_url" in attrs or "model_kind" in attrs):
            candidate = (
                attrs["base_url"] if "base_url" in attrs else getattr(existing, "base_url", "")
            )
            schemes = {"http", "https", "ws", "wss"} if kind == "realtime" else {"http", "https"}
            attrs["base_url"] = _valid_http_url(candidate, schemes)
        if "model_name" in attrs:
            name = (attrs.get("model_name") or "").strip()
            if not name:
                raise serializers.ValidationError("模型名称不能为空")
            attrs["model_name"] = name
        elif not self.partial:
            raise serializers.ValidationError("模型名称不能为空")
        if attrs.get("parameters") is not None and provider:
            try:
                attrs["parameters"] = validate_parameters(
                    provider,
                    str(
                        attrs["model_class"]
                        if "model_class" in attrs
                        else (getattr(existing, "model_class", "") or "")
                    ),
                    kind,
                    attrs["parameters"],
                )
            except ValueError as exc:
                raise serializers.ValidationError(str(exc)) from exc
        elif existing is not None and any(
            key in attrs for key in ("provider", "model_class", "model_kind")
        ):
            stored = getattr(existing, "parameters", None) or {}
            if stored:
                try:
                    attrs["parameters"] = validate_parameters(
                        str(provider),
                        str(
                            attrs["model_class"]
                            if "model_class" in attrs
                            else (getattr(existing, "model_class", "") or "")
                        ),
                        kind,
                        stored,
                    )
                except ValueError as exc:
                    raise serializers.ValidationError(str(exc)) from exc
        if attrs.get("input_types") is not None:
            attrs["input_types"] = list(dict.fromkeys(attrs["input_types"]))
        return attrs
