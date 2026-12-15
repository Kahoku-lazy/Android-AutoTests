from django.contrib import admin

from .models import AIModelConfig, AIModelSource


@admin.register(AIModelConfig)
class AIModelConfigAdmin(admin.ModelAdmin):
    list_display = (
        "api_key_env",
        "model_name",
        "source",
        "provider",
        "model_kind",
        "created_at",
    )
    search_fields = ("api_key_env", "model_name")


@admin.register(AIModelSource)
class AIModelSourceAdmin(admin.ModelAdmin):
    list_display = ("name", "credential_type", "api_key_env", "kinds", "sort_order")
    readonly_fields = (
        "name",
        "credential_type",
        "api_key_env",
        "connection",
        "kinds",
        "sort_order",
    )
    search_fields = ("name",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
