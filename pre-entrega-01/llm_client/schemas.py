from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator


class Schema(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True, hide_input_in_errors=True)


class ChatMessage(Schema):
    role: Literal['system', 'user', 'assistant']
    content: str

    @field_validator('content')
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError('Empty content')
        return value


class LLMConfig(Schema):
    provider: Literal['openai', 'anthropic']
    model: str
    api_key: SecretStr = Field(exclude=True)
    temperature: float = Field(default=0.3, ge=0, le=2, allow_inf_nan=False)
    max_tokens: int = Field(default=256, gt=0)
    timeout: float = Field(default=30, gt=0, allow_inf_nan=False)
    max_retries: int = Field(default=2, ge=0)
    max_retry_delay: float = Field(default=10, gt=0, allow_inf_nan=False)

    @field_validator('temperature', 'timeout', 'max_retry_delay', mode='before')
    @classmethod
    def numeric(cls, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError('Expected number')
        return value

    @field_validator('model')
    @classmethod
    def model_nonblank(cls, value):
        if not value.strip():
            raise ValueError('Missing model')
        return value

    @field_validator('api_key', mode='before')
    @classmethod
    def parse_key(cls, value):
        return SecretStr(value) if isinstance(value, str) else value

    @field_validator('api_key')
    @classmethod
    def key_nonblank(cls, value):
        if not value.get_secret_value().strip():
            raise ValueError('Missing credential')
        return value


class TokenUsage(Schema):
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    total_tokens: int | None = Field(default=None, ge=0)


class ModelResponse(Schema):
    text: str
    provider: Literal['openai', 'anthropic']
    model: str
    finish_reason: str | None = None
    usage: TokenUsage | None = None

    @field_validator('text')
    @classmethod
    def nonblank(cls, value):
        if not value.strip():
            raise ValueError('Empty response')
        return value
