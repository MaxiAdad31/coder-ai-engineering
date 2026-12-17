import asyncio
from contextlib import aclosing

from pydantic import ValidationError

from llm_client.exceptions import LLMError
from llm_client.providers.anthropic_client import AnthropicClient
from llm_client.providers.openai_client import OpenAIClient
from llm_client.resilience import delay
from llm_client.schemas import ChatMessage


class AsyncLLMManager:
    def __init__(self, config, adapter=None, sleep=asyncio.sleep):
        if config.provider == 'anthropic' and config.temperature > 1:
            raise LLMError('configuration')
        if config.provider == 'openai' and config.model.startswith(('o1', 'o3', 'o4', 'gpt-5')):
            raise LLMError('configuration')
        self.config = config
        factory = {'openai': OpenAIClient, 'anthropic': AnthropicClient}
        self.adapter = adapter if adapter is not None else factory[config.provider](config)
        self.sleep = sleep
        self.closed = False

    def validate(self, messages):
        if self.closed:
            raise LLMError('closed')
        try:
            if not messages or any(not isinstance(m, ChatMessage) for m in messages):
                raise ValueError('Invalid messages')
            messages = [ChatMessage.model_validate(m.model_dump()) for m in messages]
        except (ValueError, TypeError, ValidationError):
            raise LLMError('validation') from None
        seen = False
        for message in messages:
            if message.role == 'system' and seen:
                raise LLMError('validation')
            seen = seen or message.role != 'system'
        if not seen:
            raise LLMError('validation')
        return messages

    async def generate(self, messages):
        messages = self.validate(messages)
        for attempt in range(self.config.max_retries + 1):
            try:
                return await self.adapter.generate(messages)
            except LLMError as error:
                wait = delay(error, attempt, self.config)
                if wait is None:
                    raise
                await self.sleep(wait)

    async def stream(self, messages):
        messages = self.validate(messages)
        emitted = usable = False
        for attempt in range(self.config.max_retries + 1):
            try:
                async with aclosing(self.adapter.stream(messages)) as fragments:
                    async for fragment in fragments:
                        if fragment:
                            emitted = True
                            usable = usable or bool(fragment.strip())
                            yield fragment
                if not usable:
                    raise LLMError('empty_response')
                return
            except LLMError as error:
                wait = delay(error, attempt, self.config)
                if emitted or wait is None:
                    raise
                await self.sleep(wait)

    async def close(self):
        if not self.closed:
            self.closed = True
            await self.adapter.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()
