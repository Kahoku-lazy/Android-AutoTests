from backend.apps.model_config.services import catalog
from engines.backend_bridge.models import discover_models


def discover_model_names(source_name: str) -> dict:
    source = catalog.get_model_source(source_name)
    connection = dict(source.connection or {})
    base_url = str(connection.get("base_url") or connection.get("host") or "")
    return discover_models(source.api_key_env, base_url)
