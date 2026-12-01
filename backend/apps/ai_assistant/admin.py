from django.contrib import admin

from .models import AIAssistant


@admin.register(AIAssistant)
class AIAssistantAdmin(admin.ModelAdmin):
    list_display = ("assistant_id", "display_name", "agent_kind", "model_config", "created_at")
    search_fields = ("assistant_id", "display_name")
