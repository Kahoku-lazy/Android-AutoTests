from django.db import models


class KnowledgeModule(models.Model):
    name = models.CharField(max_length=64, unique=True)
    description = models.CharField(max_length=200)
    data_dir = models.CharField(max_length=500)
    enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ks_modules"
        ordering = ["name"]
        verbose_name = "知识库模块"
        verbose_name_plural = "知识库模块"

    def __str__(self):
        return f"{self.name} [{'启用' if self.enabled else '禁用'}]"


class RetrievalSettings(models.Model):
    embedding_model = models.ForeignKey(
        "model_config.AICredentialModel",
        db_column="embedding_model",
        on_delete=models.PROTECT,
        related_name="knowledge_retrieval_settings",
    )
    top_k = models.PositiveIntegerField(default=4)
    score_threshold = models.FloatField(default=0.45)
    chunk_size = models.PositiveIntegerField(default=400)
    chunk_overlap = models.PositiveIntegerField(default=60)
    index_epoch = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "ks_retrieval_settings"
        verbose_name = "知识库检索配置"
        verbose_name_plural = "知识库检索配置"

    def __str__(self):
        return f"epoch {self.index_epoch} / top_k {self.top_k}"
