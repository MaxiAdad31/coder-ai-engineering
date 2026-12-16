import pytest
from pydantic import ValidationError

from llm_client.schemas import ChatMessage, LLMConfig


def test_valid_message_preserves_text():
    assert ChatMessage(role="user", content=" hello ").content == " hello "


@pytest.mark.parametrize("role,content", [("tool", "x"), ("user", " "), ("user", 123)])
def test_invalid_message(role, content):
    with pytest.raises(ValidationError):
        ChatMessage(role=role, content=content)


@pytest.mark.parametrize("field,value", [("temperature", True), ("temperature", float("nan")),
                                        ("max_tokens", 1.5), ("max_tokens", True),
                                        ("timeout", 0), ("max_retries", -1), ("model", " ")])
def test_invalid_config(field, value):
    data = {"provider": "openai", "model": "test-model", "api_key": "dummy"}
    data[field] = value
    with pytest.raises(ValidationError):
        LLMConfig(**data)
