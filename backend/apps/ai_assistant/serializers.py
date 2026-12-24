from rest_framework import serializers

AGENT_KIND_VALUES = ("executor", "verifier", "planner")


class ModelOptionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    provider = serializers.CharField()
    source = serializers.CharField()
    model_class = serializers.CharField()
    model_name = serializers.CharField()
    model_kind = serializers.CharField()


class AssistantInputSerializer(serializers.Serializer):
    display_name = serializers.CharField(required=False, max_length=200)
    model_config_id = serializers.IntegerField(required=False, min_value=1)
    system_prompt = serializers.CharField(required=False, allow_blank=True)
    agent_kind = serializers.ChoiceField(choices=AGENT_KIND_VALUES, required=False)
    tools = serializers.ListField(required=False, child=serializers.DictField())
    skills = serializers.ListField(required=False, child=serializers.CharField())
    revision = serializers.IntegerField(required=False)

    def validate_display_name(self, value):
        name = (value or "").strip()
        if not name:
            raise serializers.ValidationError("名称不能为空")
        return name

    def validate_skills(self, value):
        from engines.backend_bridge.skills.registry import list_skills

        known = {skill.name for skill in list_skills(include_admin=True)}
        unknown = [name for name in value if name not in known]
        if unknown:
            raise serializers.ValidationError(f"未知技能：{', '.join(unknown)}")
        return list(dict.fromkeys(value))


class AssistantOutputSerializer(serializers.Serializer):
    assistant_id = serializers.CharField()
    display_name = serializers.CharField()
    has_avatar = serializers.SerializerMethodField()
    marker = serializers.CharField()
    model_config_id = serializers.IntegerField(allow_null=True)
    provider = serializers.SerializerMethodField()
    api_key_env = serializers.SerializerMethodField()
    model_name = serializers.SerializerMethodField()
    base_url = serializers.SerializerMethodField()
    system_prompt = serializers.CharField()
    agent_kind = serializers.CharField()
    tools = serializers.JSONField()
    skills = serializers.JSONField()
    release_state = serializers.CharField()
    revision = serializers.IntegerField()
    created_at = serializers.DateTimeField()

    def get_has_avatar(self, obj) -> bool:
        return bool(obj.avatar)

    def _config(self, obj):
        return obj.model_config if obj.model_config_id else None

    def get_provider(self, obj) -> str:
        config = self._config(obj)
        return config.provider if config else ""

    def get_api_key_env(self, obj) -> str:
        config = self._config(obj)
        return config.source.api_key_env if config else ""

    def get_model_name(self, obj) -> str:
        config = self._config(obj)
        return config.model_name if config else ""

    def get_base_url(self, obj) -> str:
        config = self._config(obj)
        if not config:
            return ""
        connection = dict(config.source.connection or {})
        return str(connection.get("base_url") or connection.get("host") or "")


class SopWorkflowInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    orchestration = serializers.CharField(max_length=16, required=False, default="sop")
    kind = serializers.CharField(max_length=32, required=False, default="ui_automation")
    executor_assistant_id = serializers.CharField(max_length=12, required=False, allow_blank=True)
    verifier_assistant_id = serializers.CharField(max_length=12, required=False, allow_blank=True)
    leader_assistant_id = serializers.CharField(max_length=12, required=False, allow_blank=True)
    members = serializers.ListField(child=serializers.DictField(), required=False, default=list)
    revision = serializers.IntegerField(required=False, min_value=0)

    def validate_name(self, value: str) -> str:
        name = (value or "").strip()
        if not name:
            raise serializers.ValidationError("名称不能为空")
        return name


class SopWorkflowOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    orchestration = serializers.CharField()
    kind = serializers.CharField()
    executor_assistant_id = serializers.CharField()
    verifier_assistant_id = serializers.CharField()
    leader_assistant_id = serializers.CharField()
    members = serializers.JSONField()
    release_state = serializers.CharField()
    revision = serializers.IntegerField()
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()
