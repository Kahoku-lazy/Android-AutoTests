from django.db import models


class AIModelConfig(models.Model):
    PROVIDER_CHOICES = [
        ("deepseek", "deepseek"),
        ("dashscope", "dashscope"),
        ("openai", "openai"),
    ]
    API_KEY_CHOICES = [
        ("DEEPSEEK_API_KEY", "DEEPSEEK_API_KEY"),
        ("DASHSCOPE_API_KEY", "DASHSCOPE_API_KEY"),
        ("OPENAI_API_KEY", "OPENAI_API_KEY"),
    ]

    provider = models.CharField(max_length=32, choices=PROVIDER_CHOICES)
    api_key_env = models.CharField(max_length=64, choices=API_KEY_CHOICES)
    model_class = models.CharField(max_length=40, default="", blank=True)
    model_kind = models.CharField(max_length=32, default="chat", blank=True)
    parameters = models.JSONField(default=dict, blank=True)
    input_types = models.JSONField(null=True, blank=True)
    context_size = models.PositiveIntegerField(null=True, blank=True)
    enabled = models.BooleanField(default=True)
    voice = models.CharField(max_length=64, default="", blank=True)
    dimensions = models.PositiveIntegerField(null=True, blank=True)
    base_url = models.CharField(max_length=500, default="", blank=True)
    model_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ai_model_configs"
        verbose_name = "模型配置"
        verbose_name_plural = "模型配置"
        constraints = [
            models.UniqueConstraint(
                fields=["api_key_env", "model_name"],
                name="uniq_ai_model_config_key_model",
            )
        ]

    def __str__(self):
        return f"{self.api_key_env} / {self.model_name}"
