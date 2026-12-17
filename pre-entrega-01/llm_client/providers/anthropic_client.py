from llm_client.base import BaseLLMClient
from llm_client.exceptions import LLMError
from llm_client.resilience import classify
from llm_client.schemas import ModelResponse, TokenUsage


class AnthropicClient(BaseLLMClient):
    def __init__(self, config, sdk=None):
        from anthropic import AsyncAnthropic

        self.config = config
        self.sdk = sdk if sdk is not None else AsyncAnthropic(
            api_key=config.api_key.get_secret_value(), timeout=config.timeout, max_retries=0)

    def params(self, messages):
        params = dict(model=self.config.model, temperature=self.config.temperature,
                      max_tokens=self.config.max_tokens,
                      messages=[m.model_dump() for m in messages if m.role != 'system'])
        system = '\n\n'.join(m.content for m in messages if m.role == 'system')
        if system:
            params['system'] = system
        return params

    async def generate(self, messages):
        from anthropic import APIError

        try:
            result = await self.sdk.messages.create(**self.params(messages))
        except APIError as exc:
            raise classify(exc) from None
        text = ''.join(block.text for block in result.content if block.type == 'text')
        if not text.strip():
            raise LLMError('empty_response')
        usage = result.usage
        return ModelResponse(text=text, provider='anthropic', model=result.model or self.config.model,
                             finish_reason=result.stop_reason,
                             usage=TokenUsage(input_tokens=usage.input_tokens,
                                              output_tokens=usage.output_tokens,
                                              total_tokens=usage.input_tokens + usage.output_tokens)
                             if usage else None)

    async def stream(self, messages):
        from anthropic import APIError

        try:
            async with self.sdk.messages.stream(**self.params(messages)) as stream:
                async for text in stream.text_stream:
                    if text:
                        yield text
        except APIError as exc:
            raise classify(exc) from None

    async def close(self):
        await self.sdk.close()
