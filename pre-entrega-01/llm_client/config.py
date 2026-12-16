import os

from dotenv import load_dotenv
from pydantic import ValidationError

from llm_client.exceptions import LLMError
from llm_client.schemas import LLMConfig


def load_config() -> LLMConfig:
    load_dotenv()
    provider = os.getenv('LLM_PROVIDER', '')
    try:
        return LLMConfig(
            provider=provider, model=os.getenv('LLM_MODEL', ''),
            api_key=os.getenv(f'{provider.upper()}_API_KEY', ''),
            temperature=float(os.getenv('LLM_TEMPERATURE', '0.3')),
            max_tokens=int(os.getenv('LLM_MAX_TOKENS', '256')),
            timeout=float(os.getenv('LLM_TIMEOUT', '30')),
            max_retries=int(os.getenv('LLM_MAX_RETRIES', '2')),
            max_retry_delay=float(os.getenv('LLM_MAX_RETRY_DELAY', '10')),
        )
    except (ValueError, ValidationError):
        raise LLMError('configuration') from None
