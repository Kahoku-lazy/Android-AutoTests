from rest_framework import serializers

from .services.model_listing import DEFAULT_PROTOCOL, PROTOCOL_LABELS


class ApiCredentialDiscoverSerializer(serializers.Serializer):
    api_protocol = serializers.ChoiceField(
        choices=list(PROTOCOL_LABELS),
        default=DEFAULT_PROTOCOL,
    )
    base_url = serializers.CharField(max_length=500, allow_blank=True)
    api_key = serializers.CharField(
        max_length=4096,
        required=False,
        allow_blank=True,
        write_only=True,
        trim_whitespace=False,
    )


class ApiCredentialModelInputSerializer(serializers.Serializer):
    model_id = serializers.CharField(max_length=191)
    display_name = serializers.CharField(
        max_length=191,
        required=False,
        allow_blank=True,
        default="",
    )
    owned_by = serializers.CharField(
        max_length=128,
        required=False,
        allow_blank=True,
        default="",
    )
    model_kind = serializers.CharField(
        max_length=32,
        required=False,
        allow_blank=True,
        default="",
    )
    model_class = serializers.CharField(
        max_length=64,
        required=False,
        allow_blank=True,
        default="",
    )
    dimensions = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )
    metadata = serializers.JSONField(required=False, default=dict)

    def validate_metadata(self, value):
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise serializers.ValidationError("模型附加信息必须是对象")
        return value


class ApiCredentialCreateSerializer(ApiCredentialDiscoverSerializer):
    name = serializers.CharField(max_length=64)
    models = ApiCredentialModelInputSerializer(many=True, required=False)

    def validate_name(self, value):
        name = str(value or "").strip()
        if not name:
            raise serializers.ValidationError("请填写配置名称")
        return name


class ApiCredentialModelClassificationSerializer(serializers.Serializer):
    model_kind = serializers.CharField(
        max_length=32,
        required=False,
        allow_blank=True,
    )
    model_class = serializers.CharField(
        max_length=64,
        required=False,
        allow_blank=True,
    )
    dimensions = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )

    def validate_model_kind(self, value):
        return str(value or "").strip()

    def validate_model_class(self, value):
        return str(value or "").strip()
