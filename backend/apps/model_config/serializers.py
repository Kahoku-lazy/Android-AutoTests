from rest_framework import serializers

from utils.model_provider import FORMATTER_CHOICES

from .services import credentials

MODEL_KIND_CHOICES = list(credentials.SUPPORTED_MODEL_KINDS)


def _normalize_input_types(value):
    cleaned = list(
        dict.fromkeys(str(item or "").strip() for item in value if str(item or "").strip())
    )
    if not cleaned:
        raise serializers.ValidationError("请至少选择一种支持的输入")
    return cleaned


class ModelSourceSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    credential_type = serializers.CharField(read_only=True)
    api_key_env = serializers.CharField(read_only=True)
    connection = serializers.JSONField(read_only=True)
    kinds = serializers.ListField(child=serializers.CharField(), read_only=True)
    sort_order = serializers.IntegerField(read_only=True)


class ModelCredentialSchemaViewSerializer(serializers.Serializer):
    credentials = serializers.ListField(read_only=True)


class ModelCatalogViewSerializer(serializers.Serializer):
    credential_type = serializers.CharField(read_only=True)
    model_kind = serializers.CharField(read_only=True)
    model_classes = serializers.ListField(read_only=True)


class ModelDiscoverSerializer(serializers.Serializer):
    credential_type = serializers.CharField(max_length=64)
    base_url = serializers.CharField(max_length=500, required=False, allow_blank=True)
    api_key = serializers.CharField(
        max_length=4096,
        required=False,
        allow_blank=True,
        write_only=True,
        trim_whitespace=False,
    )
    model_kind = serializers.ChoiceField(choices=MODEL_KIND_CHOICES)

    def validate(self, attrs):
        credential_type = str(attrs.get("credential_type") or "").strip()
        if not credential_type:
            raise serializers.ValidationError("缺少 API 协议")
        attrs["credential_type"] = credential_type
        attrs["base_url"] = str(attrs.get("base_url") or "").strip()
        return attrs


class ModelQuickCreateSerializer(serializers.Serializer):
    credential_type = serializers.CharField(max_length=64)
    base_url = serializers.CharField(max_length=500, required=False, allow_blank=True)
    api_key = serializers.CharField(
        max_length=4096,
        required=False,
        allow_blank=True,
        write_only=True,
        trim_whitespace=False,
    )
    provider = serializers.CharField(max_length=32, required=False, allow_blank=True)
    model_kind = serializers.ChoiceField(choices=MODEL_KIND_CHOICES)
    input_types = serializers.ListField(
        child=serializers.CharField(max_length=40), required=False, allow_empty=True
    )
    model_input_types = serializers.DictField(
        child=serializers.ListField(child=serializers.CharField(max_length=40)),
        required=False,
    )
    model_names = serializers.ListField(
        child=serializers.CharField(max_length=100, trim_whitespace=False),
        allow_empty=False,
    )
    formatter = serializers.ChoiceField(
        choices=FORMATTER_CHOICES, required=False, allow_blank=True, allow_null=True
    )
    dimensions = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_input_types(self, value):
        return _normalize_input_types(value)


class ModelQuickUpdateSerializer(serializers.Serializer):
    credential_type = serializers.CharField(max_length=64, required=False)
    base_url = serializers.CharField(max_length=500, required=False, allow_blank=True)
    api_key = serializers.CharField(
        max_length=4096,
        required=False,
        allow_blank=True,
        write_only=True,
        trim_whitespace=False,
    )
    provider = serializers.CharField(max_length=32, required=False, allow_blank=True)
    model_kind = serializers.ChoiceField(choices=MODEL_KIND_CHOICES, required=False)
    model_name = serializers.CharField(max_length=100, required=False)
    input_types = serializers.ListField(
        child=serializers.CharField(max_length=40), required=False, allow_empty=True
    )
    formatter = serializers.ChoiceField(
        choices=FORMATTER_CHOICES, required=False, allow_blank=True, allow_null=True
    )
    dimensions = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def validate_input_types(self, value):
        return _normalize_input_types(value)


class ModelConfigSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    provider = serializers.CharField(read_only=True)
    source = serializers.CharField(read_only=True)
    credential_type = serializers.CharField(read_only=True)
    connection = serializers.JSONField(read_only=True)
    billing_provider = serializers.CharField(read_only=True)
    model_class = serializers.CharField(read_only=True)
    formatter = serializers.CharField(read_only=True)
    model_kind = serializers.CharField(read_only=True)
    input_types = serializers.ListField(
        child=serializers.CharField(), read_only=True, allow_null=True
    )
    context_size = serializers.IntegerField(read_only=True, allow_null=True)
    enabled = serializers.BooleanField(read_only=True)
    voice = serializers.CharField(read_only=True)
    dimensions = serializers.IntegerField(read_only=True, allow_null=True)
    api_key_env = serializers.CharField(read_only=True)
    base_url = serializers.CharField(read_only=True)
    model_name = serializers.CharField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
