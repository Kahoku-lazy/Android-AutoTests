from __future__ import annotations

from django.apps import AppConfig


class ModelObservabilityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "backend.apps.model_observability"
    verbose_name = "模型调用观测"

    def ready(self) -> None:
        from engines.ae_harness.middleware.usage_monitor import set_usage_sink

        from .api import record_model_call

        set_usage_sink(record_model_call)
