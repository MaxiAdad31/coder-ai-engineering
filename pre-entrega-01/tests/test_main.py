from unittest.mock import AsyncMock

import pytest

import main
from llm_client.exceptions import LLMError


@pytest.mark.asyncio
async def test_config_failure(monkeypatch):
    def fail():
        raise LLMError('configuration')
    monkeypatch.setattr(main, 'load_config', fail)
    assert await main.run() == 1


@pytest.mark.asyncio
async def test_demo(monkeypatch):
    from test_manager import manager
    client = manager()
    monkeypatch.setattr(main, 'load_config', lambda: client.config)
    monkeypatch.setattr(main, 'AsyncLLMManager', lambda config: client)
    assert await main.run() == 0
    client = manager()
    client.adapter.generate = AsyncMock(side_effect=LLMError('quota'))
    monkeypatch.setattr(main, 'AsyncLLMManager', lambda config: client)
    assert await main.run() == 1
