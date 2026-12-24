from django.apps import AppConfig


class ModelConfigConfig(AppConfig):
    name = "backend.apps.model_config"
    verbose_name = "模型目录"

    def ready(self) -> None:
        from engines.backend_bridge.models import set_secret_resolver

        from .services.secrets import resolve_secret

        set_secret_resolver(resolve_secret)
