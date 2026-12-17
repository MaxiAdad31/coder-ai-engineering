from llm_client.base import BaseLLMClient
from llm_client.exceptions import LLMError
from llm_client.resilience import classify
from llm_client.schemas import ModelResponse, TokenUsage


class OpenAIClient(BaseLLMClient):
    def __init__(self, config, sdk=None):
        from openai import AsyncOpenAI

        self.config = config
        self.sdk = sdk if sdk is not None else AsyncOpenAI(
            api_key=config.api_key.get_secret_value(), timeout=config.timeout, max_retries=0)

    def params(self, messages):
        return dict(model=self.config.model, temperature=self.config.temperature,
                    max_completion_tokens=self.config.max_tokens,
                    messages=[m.model_dump() for m in messages])

    async def generate(self, messages):
        from openai import APIError

        try:
            result = await self.sdk.chat.completions.create(**self.params(messages))
        except APIError as exc:
            raise classify(exc) from None
        choice = result.choices[0] if result.choices else None
        text = choice.message.content if choice else None
        if not text or not text.strip():
            raise LLMError('empty_response')
        usage = result.usage
        return ModelResponse(text=text, provider='openai', model=result.model or self.config.model,
                             finish_reason=choice.finish_reason,
                             usage=TokenUsage(input_tokens=usage.prompt_tokens,
                                              output_tokens=usage.completion_tokens,
                                              total_tokens=usage.total_tokens) if usage else None)

    async def stream(self, messages):
        from openai import APIError

        try:
            stream = await self.sdk.chat.completions.create(**self.params(messages), stream=True)
            async with stream:
                async for event in stream:
                    if event.choices and event.choices[0].delta.content:
                        yield event.choices[0].delta.content
        except APIError as exc:
            raise classify(exc) from None

    async def close(self):
        await self.sdk.close()
