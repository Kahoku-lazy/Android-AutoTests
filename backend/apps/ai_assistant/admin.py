from django.contrib import admin

from .models import AIAssistant, AssistantModelConfig


@admin.register(AIAssistant)
class AIAssistantAdmin(admin.ModelAdmin):
    list_display = ("assistant_id", "display_name", "agent_kind", "model_summary", "created_at")
    search_fields = ("assistant_id", "display_name")

    @admin.display(description="模型配置")
    def model_summary(self, obj):
        try:
            binding = obj.agent_model_config
        except AssistantModelConfig.DoesNotExist:
            return ""
        return str(binding.credential_model)
