import asyncio
import sys

import pytest
from anthropic import AsyncAnthropic
from dotenv import dotenv_values
from openai import AsyncOpenAI
from pydantic import BaseModel, SecretStr


def test_python_and_imports():
    assert sys.version_info[:2] == (3, 12)
    assert callable(AsyncOpenAI)
    assert callable(AsyncAnthropic)
    assert callable(dotenv_values)


def test_secret_repr():
    class Example(BaseModel):
        key: SecretStr

    assert "dummy-secret" not in repr(Example(key="dummy-secret"))


@pytest.mark.asyncio
async def test_async_scheduler():
    event = asyncio.Event()
    asyncio.get_running_loop().call_soon(event.set)
    await asyncio.wait_for(event.wait(), timeout=1)
