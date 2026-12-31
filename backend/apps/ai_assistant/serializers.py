from rest_framework import serializers

from .models import AssistantModelConfig

AGENT_KIND_VALUES = ("executor", "verifier", "planner")


class AssistantInputSerializer(serializers.Serializer):
    display_name = serializers.CharField(required=False, max_length=200)
    credential_model_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=1,
    )
    model_parameters = serializers.JSONField(required=False)
    supports_text = serializers.BooleanField(required=False)
    supports_image = serializers.BooleanField(required=False)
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
    credential_model_id = serializers.SerializerMethodField()
    credential_id = serializers.SerializerMethodField()
    model_kind = serializers.SerializerMethodField()
    model_class = serializers.SerializerMethodField()
    model_parameters = serializers.SerializerMethodField()
    supports_text = serializers.SerializerMethodField()
    supports_image = serializers.SerializerMethodField()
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

    def _agent_config(self, obj):
        try:
            return obj.agent_model_config
        except AssistantModelConfig.DoesNotExist:
            return None

    def get_credential_model_id(self, obj) -> int | None:
        binding = self._agent_config(obj)
        return binding.credential_model_id if binding else None

    def get_credential_id(self, obj) -> int | None:
        binding = self._agent_config(obj)
        return binding.credential_model.credential_id if binding else None

    def get_model_kind(self, obj) -> str:
        binding = self._agent_config(obj)
        return binding.credential_model.model_kind if binding else ""

    def get_model_class(self, obj) -> str:
        binding = self._agent_config(obj)
        return binding.credential_model.model_class if binding else ""

    def get_model_parameters(self, obj) -> dict:
        binding = self._agent_config(obj)
        return dict(binding.parameters or {}) if binding else {}

    def get_supports_text(self, obj) -> bool:
        binding = self._agent_config(obj)
        return bool(binding.supports_text) if binding else False

    def get_supports_image(self, obj) -> bool:
        binding = self._agent_config(obj)
        return bool(binding.supports_image) if binding else False

    def get_provider(self, obj) -> str:
        binding = self._agent_config(obj)
        if binding:
            return binding.credential_model.credential.name
        return ""

    def get_api_key_env(self, obj) -> str:
        binding = self._agent_config(obj)
        if binding:
            return ""
        return ""

    def get_model_name(self, obj) -> str:
        binding = self._agent_config(obj)
        if binding:
            return binding.credential_model.model_id
        return ""

    def get_base_url(self, obj) -> str:
        binding = self._agent_config(obj)
        if binding:
            return binding.credential_model.credential.base_url
        return ""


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
