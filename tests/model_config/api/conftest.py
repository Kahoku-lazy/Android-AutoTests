import pytest

from backend.apps.model_config.models import AIModelSource

_SOURCES = (
    (
        "DASHSCOPE",
        "dashscope_credential",
        "DASHSCOPE_API_KEY",
        {"base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1"},
        ["chat", "tts", "asr", "realtime", "embedding"],
        0,
    ),
    (
        "DEEPSEEK",
        "deepseek_credential",
        "DEEPSEEK_API_KEY",
        {"base_url": "https://api.deepseek.com"},
        ["chat"],
        1,
    ),
    (
        "TESTLLM",
        "openai_credential",
        "OPENAI_API_KEY",
        {"base_url": "https://test-llm.lanjingerp.com/v1"},
        ["chat", "asr"],
        2,
    ),
)


@pytest.fixture(autouse=True)
def seed_model_sources(db):
    for name, credential_type, api_key_env, connection, kinds, sort_order in _SOURCES:
        AIModelSource.objects.update_or_create(
            name=name,
            defaults={
                "credential_type": credential_type,
                "api_key_env": api_key_env,
                "connection": connection,
                "kinds": kinds,
                "sort_order": sort_order,
            },
        )
