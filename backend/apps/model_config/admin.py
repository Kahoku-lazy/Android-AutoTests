from django.contrib import admin

from .models import AIModelConfig, AIModelSource


@admin.register(AIModelConfig)
class AIModelConfigAdmin(admin.ModelAdmin):
    list_display = (
        "source_api_key_env",
        "model_name",
        "source",
        "provider",
        "model_kind",
        "created_at",
    )
    list_select_related = ("source",)
    search_fields = ("source__api_key_env", "source__name", "model_name")

    @admin.display(description="API 密钥引用", ordering="source__api_key_env")
    def source_api_key_env(self, obj):
        return obj.source.api_key_env


@admin.register(AIModelSource)
class AIModelSourceAdmin(admin.ModelAdmin):
    list_display = ("name", "credential_type", "api_key_env", "kinds", "sort_order")
    exclude = ("api_key_encrypted",)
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
