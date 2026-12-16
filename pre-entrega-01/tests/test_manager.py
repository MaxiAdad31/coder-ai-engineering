import asyncio
from contextlib import aclosing
from unittest.mock import AsyncMock

import pytest

from llm_client.exceptions import LLMError
from llm_client.manager import AsyncLLMManager
from llm_client.schemas import ChatMessage, LLMConfig, ModelResponse


class Fake:
    def __init__(self):
        self.generate = AsyncMock(return_value=ModelResponse(text='ok', provider='openai', model='test'))
        self.close = AsyncMock()
        self.parts = ['a', ' b']
        self.closed_stream = False

    async def stream(self, messages):
        try:
            for part in self.parts:
                if isinstance(part, Exception):
                    raise part
                yield part
        finally:
            self.closed_stream = True


def manager(**kwargs):
    return AsyncLLMManager(LLMConfig(provider='openai', model='test', api_key='dummy', **kwargs), adapter=Fake(), sleep=AsyncMock())


MESSAGES = [ChatMessage(role='user', content='hello')]


@pytest.mark.asyncio
async def test_generate_and_close():
    async with manager() as client:
        assert (await client.generate(MESSAGES)).text == 'ok'
    await client.close()
    client.adapter.close.assert_awaited_once()
    with pytest.raises(LLMError, match='closed'):
        await client.generate(MESSAGES)


@pytest.mark.asyncio
@pytest.mark.parametrize('messages', [[], ['bad'], [ChatMessage(role='system', content='x')], MESSAGES + [ChatMessage(role='system', content='x')]])
async def test_invalid(messages):
    client = manager()
    with pytest.raises(LLMError, match='validation'):
        await client.generate(messages)
    client.adapter.generate.assert_not_called()


@pytest.mark.asyncio
async def test_retry():
    client = manager()
    client.adapter.generate.side_effect = [LLMError('connection', True), ModelResponse(text='ok', provider='openai', model='test')]
    assert (await client.generate(MESSAGES)).text == 'ok'
    client.sleep.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_stream():
    client = manager()
    assert [x async for x in client.stream(MESSAGES)] == ['a', ' b']
    async with aclosing(client.stream(MESSAGES)) as stream:
        assert await anext(stream) == 'a'
    assert client.adapter.closed_stream


@pytest.mark.asyncio
async def test_partial():
    client = manager()
    client.adapter.parts = ['a', LLMError('connection', True)]
    async with aclosing(client.stream(MESSAGES)) as stream:
        assert await anext(stream) == 'a'
        with pytest.raises(LLMError):
            await anext(stream)
    client.sleep.assert_not_called()


@pytest.mark.asyncio
async def test_empty_and_cancel():
    client = manager()
    client.adapter.parts = [' ']
    with pytest.raises(LLMError, match='empty_response'):
        _ = [x async for x in client.stream(MESSAGES)]
    client.adapter.generate.side_effect = asyncio.CancelledError()
    with pytest.raises(asyncio.CancelledError):
        await client.generate(MESSAGES)
