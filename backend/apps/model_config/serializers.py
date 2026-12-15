from rest_framework import serializers

from .services import catalog, credentials
from .services.params import validate_parameters

MODEL_KIND_CHOICES = ["chat", "tts", "asr", "realtime", "embedding"]


class ModelSourceSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=32)
    credential_type = serializers.CharField(max_length=64)
    api_key_env = serializers.CharField(required=False, allow_blank=True, max_length=64)
    connection = serializers.JSONField(required=False)
    kinds = serializers.ListField(child=serializers.CharField(), read_only=True)
    sort_order = serializers.IntegerField(required=False, min_value=0)

    def validate(self, attrs):
        existing = self.context.get("existing")
        credential_type = attrs.get("credential_type") or getattr(existing, "credential_type", "")
        api_key_env = (
            attrs.get("api_key_env")
            if "api_key_env" in attrs
            else getattr(existing, "api_key_env", "")
        )
        connection = (
            attrs["connection"] if "connection" in attrs else getattr(existing, "connection", {})
        )
        if not str(credential_type or "").strip():
            raise serializers.ValidationError("凭证类型不能为空")
        try:
            attrs["credential_type"] = credential_type
            attrs["connection"] = credentials.validate_source(
                credential_type, api_key_env, connection or {}
            )
            attrs["kinds"] = credentials.credential_kinds(credential_type)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        return attrs


class ModelCredentialSchemaViewSerializer(serializers.Serializer):
    credentials = serializers.ListField(read_only=True)


class ModelCatalogViewSerializer(serializers.Serializer):
    credential_type = serializers.CharField(read_only=True)
    model_kind = serializers.CharField(read_only=True)
    model_classes = serializers.ListField(read_only=True)


class ModelDiscoverSerializer(serializers.Serializer):
    source = serializers.CharField(max_length=32)

    def validate_source(self, value):
        try:
            catalog.get_model_source(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        return str(value).strip()


class ModelConfigSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    provider = serializers.CharField(read_only=True)
    source = serializers.CharField(required=False, allow_blank=False, max_length=32)
    credential_type = serializers.CharField(read_only=True)
    connection = serializers.JSONField(read_only=True)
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
    api_key_env = serializers.CharField(read_only=True)
    base_url = serializers.CharField(read_only=True)
    model_name = serializers.CharField(required=False, allow_blank=True, max_length=100)

    def validate(self, attrs):
        manual = [
            field
            for field in ("provider", "api_key_env", "base_url", "credential_type", "connection")
            if field in self.initial_data
        ]
        if manual:
            raise serializers.ValidationError(
                f"{'、'.join(manual)} 由模型来源预置决定，不能手工提交"
            )
        existing = self.context.get("existing")
        source_name = attrs.get("source") or getattr(existing, "source", "")
        if not source_name:
            raise serializers.ValidationError("必须选择模型来源")
        kind = attrs.get("model_kind") or getattr(existing, "model_kind", None) or "chat"
        try:
            source, provider = catalog.resolve_source_fields(source_name, kind)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc
        connection = dict(source.connection or {})
        attrs["source"] = source.name
        attrs["provider"] = provider
        attrs["api_key_env"] = source.api_key_env
        attrs["base_url"] = str(connection.get("base_url") or connection.get("host") or "")
        if kind == "embedding":
            dims = (
                attrs["dimensions"]
                if "dimensions" in attrs
                else getattr(existing, "dimensions", None)
            )
            if not dims:
                raise serializers.ValidationError("向量维度必须是正整数")
            attrs["voice"] = ""
        if "model_name" in attrs:
            name = (attrs.get("model_name") or "").strip()
            if not name:
                raise serializers.ValidationError("模型名称不能为空")
            attrs["model_name"] = name
        elif not self.partial:
            raise serializers.ValidationError("模型名称不能为空")
        model_class = (
            attrs["model_class"]
            if "model_class" in attrs
            else (getattr(existing, "model_class", "") or "")
        )
        if model_class:
            try:
                classes = credentials.model_classes(source.credential_type, kind)
            except ValueError as exc:
                raise serializers.ValidationError(str(exc)) from exc
            if not any(getattr(item, "type", "") == model_class for item in classes):
                raise serializers.ValidationError(f"没有实现 {model_class!r}")
        if attrs.get("parameters") is not None:
            try:
                attrs["parameters"] = validate_parameters(
                    source.credential_type, str(model_class or ""), kind, attrs["parameters"]
                )
            except ValueError as exc:
                raise serializers.ValidationError(str(exc)) from exc
        elif existing is not None and any(
            key in attrs for key in ("source", "model_class", "model_kind")
        ):
            stored = getattr(existing, "parameters", None) or {}
            if stored:
                try:
                    attrs["parameters"] = validate_parameters(
                        source.credential_type, str(model_class or ""), kind, stored
                    )
                except ValueError as exc:
                    raise serializers.ValidationError(str(exc)) from exc
        if attrs.get("input_types") is not None:
            attrs["input_types"] = list(dict.fromkeys(attrs["input_types"]))
        return attrs
