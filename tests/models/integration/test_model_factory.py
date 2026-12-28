import pytest

from engines.ae_harness.model_factory import build_model_instance

pytestmark = pytest.mark.integration

_ENV = {
    "DASHSCOPE_API_KEY": "test-key",
    "DEEPSEEK_API_KEY": "test-key",
    "OPENAI_API_KEY": "test-key",
    "ANTHROPIC_API_KEY": "test-key",
    "GEMINI_API_KEY": "test-key",
}


def _build(kind: str, **spec):
    return build_model_instance(dict(spec, model_kind=kind), environ=_ENV).model


def test_chat_uses_credential_specific_agentscope_implementation():
    cases = (
        (
            "openai_credential",
            "openai",
            "OPENAI_API_KEY",
            {"base_url": "https://test-llm.lanjingerp.com/v1"},
            "OpenAIGatewayChatModel",
        ),
        (
            "deepseek_credential",
            "deepseek",
            "DEEPSEEK_API_KEY",
            {"base_url": "https://api.deepseek.com"},
            "DeepSeekToolChoiceChatModel",
        ),
        (
            "dashscope_credential",
            "dashscope",
            "DASHSCOPE_API_KEY",
            {"base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1"},
            "DashScopeChatModel",
        ),
        (
            "anthropic_credential",
            "anthropic",
            "ANTHROPIC_API_KEY",
            {"base_url": "https://api.anthropic.com"},
            "AnthropicChatModel",
        ),
        ("gemini_credential", "gemini", "GEMINI_API_KEY", {}, "GeminiChatModel"),
        ("ollama_credential", "ollama", "", {"host": "http://localhost:11434"}, "OllamaChatModel"),
    )
    for credential_type, provider, api_key_env, connection, expected in cases:
        model = _build(
            "chat",
            provider=provider,
            credential_type=credential_type,
            api_key_env=api_key_env,
            model_name="chat-model",
            connection=connection,
        )
        assert type(model).__name__ == expected


def test_speech_and_embedding_use_kind_specific_agentscope_implementations():
    embedding = _build(
        "embedding",
        provider="dashscope",
        api_key_env="DASHSCOPE_API_KEY",
        model_name="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        dimensions=1024,
    )
    tts = _build(
        "tts",
        provider="dashscope",
        api_key_env="DASHSCOPE_API_KEY",
        model_name="qwen3-tts-flash",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        voice="Cherry",
    )
    asr = _build(
        "asr",
        provider="openai",
        api_key_env="OPENAI_API_KEY",
        model_name="gpt-4o-mini-transcribe",
        base_url="https://test-llm.lanjingerp.com/v1",
    )
    realtime = _build(
        "realtime",
        provider="dashscope",
        api_key_env="DASHSCOPE_API_KEY",
        model_name="qwen3.5-omni-plus-realtime",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        voice="Tina",
    )

    assert type(embedding).__name__ == "DashScopeEmbeddingModel"
    assert type(tts).__name__ == "DashScopeTTSModel"
    assert type(asr).__name__ == "OpenAIASRModel"
    assert type(realtime).__name__ == "DashScopeRealtimeModel"


def test_factory_rejects_missing_key_and_unknown_implementation():
    with pytest.raises(ValueError, match="没有配置密钥"):
        build_model_instance(
            {
                "model_kind": "chat",
                "provider": "openai",
                "api_key_env": "OPENAI_API_KEY",
                "model_name": "chat-model",
                "base_url": "https://test-llm.lanjingerp.com/v1",
            },
            environ={},
        )

    with pytest.raises(ValueError, match="没有实现"):
        build_model_instance(
            {
                "model_kind": "embedding",
                "provider": "dashscope",
                "api_key_env": "DASHSCOPE_API_KEY",
                "model_name": "text-embedding-v4",
                "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
                "model_class": "not_a_class",
                "dimensions": 1024,
            },
            environ=_ENV,
        )


def test_chat_formatter_honours_explicit_choice_and_falls_back_to_model_class():
    base_spec = {
        "provider": "openai",
        "credential_type": "openai_credential",
        "api_key_env": "OPENAI_API_KEY",
        "model_name": "chat-model",
        "base_url": "https://test-llm.lanjingerp.com/v1",
    }
    cases = (
        ("DeepSeekMultiAgentFormatter", "DeepSeekMultiAgentFormatter"),
        ("OpenAIGatewayFormatter", "OpenAIGatewayFormatter"),
        ("DashScopeMultiAgentFormatter", "DashScopeMultiAgentFormatter"),
    )
    for formatter, expected in cases:
        model = _build("chat", **base_spec, formatter=formatter)
        assert type(model.formatter).__name__ == expected

    defaulted = _build("chat", **base_spec)
    assert type(defaulted.formatter).__name__ == "OpenAIGatewayFormatter"
    multimodal_name = _build("chat", **dict(base_spec, model_name="gpt-4o"))
    assert multimodal_name.formatter.input_types == ["text/plain"]
    declared = _build(
        "chat",
        **dict(base_spec, model_name="gpt-4o", input_types=["text/plain", "image/png"]),
    )
    assert declared.formatter.input_types == ["text/plain", "image/png"]

    with pytest.raises(ValueError, match="不支持的格式器"):
        _build("chat", **base_spec, formatter="UnknownFormatter")


def test_embedding_ignores_formatter_when_building():
    model = _build(
        "embedding",
        provider="dashscope",
        api_key_env="DASHSCOPE_API_KEY",
        model_name="text-embedding-v4",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        dimensions=1024,
        formatter="DeepSeekMultiAgentFormatter",
    )
    assert type(model).__name__ == "DashScopeEmbeddingModel"
