from django.db import models


class AIModelSource(models.Model):
    name = models.CharField(max_length=32, unique=True)
    credential_type = models.CharField(max_length=64, default="")
    api_key_env = models.CharField(max_length=64, default="", blank=True)
    api_key_encrypted = models.TextField(default="", blank=True)
    api_key_hint = models.CharField(max_length=8, default="", blank=True)
    connection = models.JSONField(default=dict, blank=True)
    kinds = models.JSONField(default=list, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = "ai_model_sources"
        ordering = ("sort_order", "id")
        verbose_name = "模型来源"
        verbose_name_plural = "模型来源"

    def __str__(self):
        return self.name


class AIModelConfig(models.Model):
    provider = models.CharField(max_length=32)
    source = models.ForeignKey(
        AIModelSource,
        on_delete=models.PROTECT,
        related_name="configs",
    )
    model_class = models.CharField(max_length=40, default="", blank=True)
    formatter = models.CharField(max_length=64, default="", blank=True)
    model_kind = models.CharField(max_length=32, default="chat", blank=True)
    input_types = models.JSONField(null=True, blank=True)
    context_size = models.PositiveIntegerField(null=True, blank=True)
    enabled = models.BooleanField(default=True)
    voice = models.CharField(max_length=64, default="", blank=True)
    dimensions = models.PositiveIntegerField(null=True, blank=True)
    model_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ai_model_configs"
        verbose_name = "模型配置"
        verbose_name_plural = "模型配置"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "model_name"],
                name="uniq_ai_model_config_source_model",
            )
        ]

    def __str__(self):
        return f"{self.source.name} / {self.model_name}"
