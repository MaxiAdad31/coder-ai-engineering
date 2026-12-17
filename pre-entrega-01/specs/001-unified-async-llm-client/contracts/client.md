# Contract — Unified Async LLM Client

```python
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
```

AsyncLLMManager(config: LLMConfig) expone las mismas operaciones y async context manager (`__aenter__`, `__aexit__`). Factory selecciona adaptador una vez. DI permite inyectar adaptador/SDK y sleep de prueba; recursos inyectados se transfieren al dueño explícitamente. No llamadas externas durante construcción. Config inválida se rechaza antes de I/O. Adaptadores implementan stream como async def con yield y async for; manager también entrega incrementalmente. Validación del stream ocurre al iniciar iteración.

```python
from contextlib import aclosing
async with AsyncLLMManager(config) as client:
    response = await client.generate(messages)
    async with aclosing(client.stream(messages)) as fragments:
        async for fragment in fragments:
            print(fragment, end="", flush=True)
```

Cierre explícito con aclose/aclosing, incluso al salir anticipadamente del loop. Cada intento cierra el stream subyacente en finally/context manager; cerrar antes de esperar retry. Cancelación se propaga, no se reintenta. close idempotente; operaciones después de cierre producen error de dominio. No prometer cierre simultáneo con solicitudes activas. Respuesta completa sin texto utilizable y stream terminado sin texto utilizable producen error de dominio. No emitir eventos vacíos, preservar espacios y orden; no retry tras cualquier fragmento entregado.

## Error contract

`LLMError` con categoría estable y mensaje seguro; subclases o categorías: configuration, validation, authentication, quota, rate_limit, connection, timeout, provider, invalid_request, empty_response, closed. Metadata interna opcional: retryable y retry_after_seconds, sin payload original. Adaptadores traducen excepciones esperadas de SDK; manager aplica presupuesto. Errores de validación Pydantic se traducen en fronteras de consumo/demo sin imprimir input. No ocultar bugs inesperados ni capturar cancelación; evitar encadenar excepciones SDK sensibles (`raise ... from None`). El consumidor puede capturar LLMError y continuar. main captura errores esperados de configuración y proveedor, imprime diagnóstico seguro y retorna código no cero; intenta ambos modos de forma independiente cuando el cliente se pudo crear. No imprime secretos ni traceback de fallos esperados.
