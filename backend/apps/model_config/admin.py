from django.contrib import admin

from .models import AICredentialModel, AIModelCredential


@admin.register(AIModelCredential)
class AIModelCredentialAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "api_protocol",
        "base_url",
        "api_key_hint",
        "last_fetched_at",
    )
    exclude = ("api_key_encrypted",)
    readonly_fields = ("api_key_hint", "last_fetched_at", "last_fetch_error")
    search_fields = ("name", "base_url")


@admin.register(AICredentialModel)
class AICredentialModelAdmin(admin.ModelAdmin):
    list_display = (
        "credential",
        "model_id",
        "display_name",
        "model_kind",
        "model_class",
        "dimensions",
        "owned_by",
        "fetched_at",
    )
    list_select_related = ("credential",)
    search_fields = ("credential__name", "model_id", "display_name")
