import pytest

from llm_client.config import load_config
from llm_client.exceptions import LLMError


def test_config(monkeypatch):
    monkeypatch.setattr('llm_client.config.load_dotenv', lambda: None)
    monkeypatch.setenv('LLM_PROVIDER', 'openai')
    monkeypatch.setenv('LLM_MODEL', 'gpt-4o-mini')
    monkeypatch.setenv('OPENAI_API_KEY', 'dummy')
    monkeypatch.setenv('LLM_MAX_TOKENS', '256')
    assert load_config().max_tokens == 256
    assert 'api_key' not in load_config().model_dump()
    monkeypatch.setenv('LLM_MAX_TOKENS', 'bad')
    with pytest.raises(LLMError):
        load_config()
