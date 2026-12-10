from django.db import models


class ModelCallRecord(models.Model):
    call_id = models.CharField(max_length=64, unique=True)
    occurred_at = models.DateTimeField(db_index=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_us = models.BigIntegerField(default=0)
    model_config_id = models.IntegerField(null=True, blank=True)
    provider = models.CharField(max_length=32, default="", blank=True)
    model = models.CharField(max_length=100, default="", blank=True)
    model_class = models.CharField(max_length=40, default="", blank=True)
    is_stream = models.BooleanField(default=False)
    input_tokens = models.BigIntegerField(default=0)
    output_tokens = models.BigIntegerField(default=0)
    cache_input_tokens = models.BigIntegerField(default=0)
    cache_creation_input_tokens = models.BigIntegerField(default=0)
    input_modalities = models.JSONField(default=dict, blank=True)
    image_degraded = models.BooleanField(default=False)
    session_id = models.CharField(max_length=64, default="", blank=True)
    error = models.CharField(max_length=200, default="", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_model_call_records"
        verbose_name = "模型调用记录"
        verbose_name_plural = "模型调用记录"
        indexes = [
            models.Index(fields=["occurred_at"], name="idx_call_time"),
            models.Index(fields=["provider", "model", "occurred_at"], name="idx_call_model_time"),
            models.Index(fields=["model_config_id", "occurred_at"], name="idx_call_config_time"),
        ]

    def __str__(self) -> str:
        return f"{self.occurred_at} {self.provider}/{self.model}"
