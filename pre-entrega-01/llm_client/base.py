from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator, Sequence

from llm_client.schemas import ChatMessage, ModelResponse


class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(self, messages: Sequence[ChatMessage]) -> ModelResponse: ...

    @abstractmethod
    def stream(self, messages: Sequence[ChatMessage]) -> AsyncGenerator[str, None]: ...

    @abstractmethod
    async def close(self) -> None: ...
