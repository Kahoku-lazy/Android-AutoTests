from __future__ import annotations

import logging

from django.apps import AppConfig

logger = logging.getLogger(__name__)


def record_safely(payload: dict) -> None:
    from django.db import close_old_connections

    from .api import record_model_call

    close_old_connections()
    try:
        record_model_call(payload)
    except Exception:  # noqa: BLE001 - 观测失败不得影响主流程
        logger.exception("model call record failed")
    finally:
        close_old_connections()


class ModelObservabilityConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "backend.apps.model_observability"
    verbose_name = "模型调用观测"

    def ready(self) -> None:
        from engines.ae_harness.middleware.usage_monitor import set_usage_sink

        set_usage_sink(record_safely)
