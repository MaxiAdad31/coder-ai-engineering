# Pre-entrega 01 — Unified Async LLM Client

**Curso:** AI Engineering · **Autor:** Maximiliano Andrés Adad

Cliente Python 3.12 para consumir OpenAI y Anthropic mediante una interfaz asíncrona común. La demostración pregunta «¿Qué es la entropía?» en generación completa y streaming. Estado: candidato a entrega; consultar `docs/quality-delivery.md` para evidencias y pendientes.

## Instalación

Desde la raíz del repositorio:

```bash
cd pre-entrega-01
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
```

Editar `.env` localmente. No versionar credenciales. Configurar la clave del proveedor elegido y un modelo habilitado. Para desarrollo instalar `python -m pip install -r requirements-dev.txt`.

| Variable | Descripción |
|---|---|
| LLM_PROVIDER | openai o anthropic |
| LLM_MODEL | ID explícito del modelo |
| OPENAI_API_KEY / ANTHROPIC_API_KEY | Clave del proveedor elegido |
| LLM_TEMPERATURE | 0.3 por defecto; rango general 0–2, Anthropic 0–1 |
| LLM_MAX_TOKENS | 256 por defecto; entero positivo |
| LLM_TIMEOUT | 30 segundos por defecto; timeout del SDK |
| LLM_MAX_RETRIES | 2 adicionales por defecto |
| LLM_MAX_RETRY_DELAY | 10 segundos por defecto |

## Ejecución

```bash
LLM_PROVIDER=openai LLM_MODEL=gpt-4o-mini LLM_MAX_RETRIES=0 python main.py
LLM_PROVIDER=anthropic LLM_MODEL=claude-haiku-4-5-20251001 LLM_MAX_RETRIES=0 python main.py
```

Cada comando realiza dos solicitudes facturables. Requiere acceso y cuota. El programa retorna 1 ante errores controlados y 0 si ambas operaciones tienen éxito. Los modelos de ejemplo fueron listados por las cuentas del piloto; no se garantiza su disponibilidad futura. Un resultado truncado por el límite de tokens no implica un fallo de transporte.

## Uso programático

```python
from contextlib import aclosing
from llm_client.config import load_config
from llm_client.manager import AsyncLLMManager
from llm_client.schemas import ChatMessage

async def example():
    messages = [ChatMessage(role="user", content="¿Qué es la entropía?")]
    async with AsyncLLMManager(load_config()) as client:
        response = await client.generate(messages)
        print(response.text)
        async with aclosing(client.stream(messages)) as fragments:
            async for fragment in fragments:
                print(fragment, end="", flush=True)
```

## Arquitectura y límites

`main.py` → `AsyncLLMManager` → adaptadores `OpenAIClient` y `AnthropicClient`, con contrato `BaseLLMClient`. Los SDK oficiales realizan I/O asíncrono. `schemas.py` valida mensajes, configuración y respuestas; `config.py` lee variables de entorno; `resilience.py` clasifica errores y calcula esperas. El manager aplica reintentos acotados y evita reiniciar streams que ya emitieron texto. Los SDK tienen reintentos internos deshabilitados. El historial pertenece al consumidor. No incluye herramientas, RAG, multimodalidad ni fallback automático. El adaptador OpenAI actual rechaza familias o1/o3/o4/gpt-5 por su política conservadora de compatibilidad; no es una afirmación de incompatibilidad universal de esas familias.

## Calidad

```bash
python -m pip install -r requirements-dev.txt
bash scripts/quality-gates.sh
```

Pruebas offline, Ruff y cobertura mínima de líneas del 85%. CI en `.github/workflows/pre-entrega-01-ci.yml` desde la raíz del repositorio. Las pruebas reales se ejecutan manualmente y no requieren exponer claves en CI.

## SDD y trazabilidad

Consultar `specs/001-unified-async-llm-client/` (spec, plan, research, data-model, contracts, tasks y checklists), `docs/quality-delivery.md` y la Constitution en `.specify/memory/constitution.md`. No confundir cobertura de líneas con cobertura de aceptación. Las tareas se cierran únicamente con evidencia.
