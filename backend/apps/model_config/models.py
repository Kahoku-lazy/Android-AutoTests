from django.db import models
from django.utils import timezone


class AIModelCredential(models.Model):
    name = models.CharField(max_length=64, unique=True)
    api_protocol = models.CharField(max_length=32, default="openai_compatible")
    base_url = models.CharField(max_length=500)
    api_key_encrypted = models.TextField(default="", blank=True)
    api_key_hint = models.CharField(max_length=8, default="", blank=True)
    last_fetched_at = models.DateTimeField(null=True, blank=True)
    last_fetch_error = models.CharField(max_length=255, default="", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ai_model_credentials"
        ordering = ("-created_at", "-id")
        verbose_name = "API 模型凭证"
        verbose_name_plural = "API 模型凭证"

    def __str__(self):
        return f"{self.name} ({self.base_url})"


class AICredentialModel(models.Model):
    credential = models.ForeignKey(
        AIModelCredential,
        on_delete=models.CASCADE,
        related_name="models",
    )
    model_id = models.CharField(max_length=191, db_collation="utf8mb4_bin")
    display_name = models.CharField(max_length=191, default="", blank=True)
    owned_by = models.CharField(max_length=128, default="", blank=True)
    model_kind = models.CharField(max_length=32, default="", blank=True)
    model_class = models.CharField(max_length=64, default="", blank=True)
    dimensions = models.PositiveIntegerField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    fetched_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ai_credential_models"
        ordering = ("model_id", "id")
        verbose_name = "凭证下的可用模型"
        verbose_name_plural = "凭证下的可用模型"
        constraints = [
            models.UniqueConstraint(
                fields=["credential", "model_id"],
                name="uniq_ai_credential_model_id",
            )
        ]

    def __str__(self):
        return self.model_id
