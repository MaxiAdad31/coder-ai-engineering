from types import SimpleNamespace as NS
from unittest.mock import AsyncMock

import pytest

from llm_client.providers.anthropic_client import AnthropicClient
from llm_client.providers.openai_client import OpenAIClient
from llm_client.schemas import ChatMessage, LLMConfig


class Stream:
    def __init__(self, items):
        self.items = items
        self.text_stream = self
        self.closed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        self.closed = True

    async def __aiter__(self):
        for item in self.items:
            yield item


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', ['openai', 'anthropic'])
async def test_provider(provider):
    config = LLMConfig(provider=provider, model='test', api_key='dummy')
    messages = [ChatMessage(role='system', content='instruction'), ChatMessage(role='user', content='hello')]
    if provider == 'openai':
        result = NS(choices=[NS(message=NS(content='ok'), finish_reason='stop')], model='test', usage=NS(prompt_tokens=1, completion_tokens=2, total_tokens=3))
        stream = Stream([NS(choices=[NS(delta=NS(content='ok'))])])
        create = AsyncMock(side_effect=[result, stream])
        sdk = NS(chat=NS(completions=NS(create=create)), close=AsyncMock())
        client = OpenAIClient(config, sdk)
    else:
        result = NS(content=[NS(type='text', text='ok')], model='test', stop_reason='end_turn', usage=NS(input_tokens=1, output_tokens=2))
        stream = Stream(['ok'])
        create = AsyncMock(return_value=result)
        sdk = NS(messages=NS(create=create, stream=lambda **kwargs: stream), close=AsyncMock())
        client = AnthropicClient(config, sdk)
    response = await client.generate(messages)
    assert response.text == 'ok'
    assert response.usage.total_tokens == 3
    assert [x async for x in client.stream(messages)] == ['ok']
    assert stream.closed
    await client.close()
    sdk.close.assert_awaited_once()
