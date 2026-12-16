import asyncio
from contextlib import aclosing

from llm_client.config import load_config
from llm_client.exceptions import LLMError
from llm_client.manager import AsyncLLMManager
from llm_client.schemas import ChatMessage


async def run():
    failed = False
    try:
        config = load_config()
        async with AsyncLLMManager(config) as client:
            messages = [ChatMessage(role='user', content='¿Qué es la entropía?')]
            print(f'{config.provider} / {config.model} — generación completa')
            try:
                print((await client.generate(messages)).text)
            except LLMError as error:
                print(error)
                failed = True
            print('Streaming:')
            try:
                async with aclosing(client.stream(messages)) as fragments:
                    async for fragment in fragments:
                        print(fragment, end='', flush=True)
                print()
            except LLMError as error:
                print(f'\n{error}')
                failed = True
    except LLMError as error:
        print(error)
        failed = True
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(asyncio.run(run()))
