from django.contrib import admin

from .models import AIModelConfig


@admin.register(AIModelConfig)
class AIModelConfigAdmin(admin.ModelAdmin):
    list_display = ("api_key_env", "model_name", "provider", "model_kind", "created_at")
    search_fields = ("api_key_env", "model_name")
