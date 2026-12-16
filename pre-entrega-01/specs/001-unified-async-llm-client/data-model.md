# Data Model

Todos los esquemas en `llm_client/schemas.py`, Pydantic v2. Validación estricta de entradas Python; conversión explícita de strings de entorno en config.py. No incluir valores de entrada sensibles en errores (`hide_input_in_errors=True` y diagnóstico sanitizado).

| Entidad | Campo | Tipo / restricción |
|---|---|---|
| ChatMessage | role | Literal system/user/assistant |
| ChatMessage | content | str estricto, no vacío ni solo espacios; preservar texto |
| LLMConfig | provider | Literal openai/anthropic |
| LLMConfig | model | str explícito no vacío ni espacios |
| LLMConfig | temperature | número finito, no bool, [0,2], default 0.3 |
| LLMConfig | max_tokens | int estricto positivo, default 256 |
| LLMConfig | timeout | número finito positivo, no bool, default 30 s |
| LLMConfig | max_retries | int estricto no negativo, default 2 |
| LLMConfig | max_retry_delay | número finito positivo, no bool, default 10 s |
| LLMConfig | api_key | SecretStr, no vacío; solo proveedor elegido; excluir de serialización |
| ModelResponse | text | str no vacío ni solo espacios |
| ModelResponse | provider | Literal openai/anthropic |
| ModelResponse | model | str modelo informado; si ausente, modelo solicitado explícitamente |
| ModelResponse | finish_reason | str o None |
| ModelResponse | usage | TokenUsage o None |
| TokenUsage | input_tokens/output_tokens/total_tokens | int no negativo o None; total solo si informado o derivable de ambos contadores conocidos |

Configuración inmutable recomendada; revalidar mensajes en frontera pública, no confiar en objetos mutados. Lista no vacía de ChatMessage; system únicamente prefijo, al menos un mensaje conversacional. Restricciones de proveedor/modelo en validación previa, sin modificar parámetros. No persistir historial. Fragmento es str no vacío; espacios significativos se preservan. Un stream compuesto solo de espacios termina con error de texto no utilizable; no se reinicia si ya emitió fragmentos.

## Variables de entorno

`LLM_PROVIDER`, `LLM_MODEL` obligatorias; `LLM_TEMPERATURE`, `LLM_MAX_TOKENS`, `LLM_TIMEOUT`, `LLM_MAX_RETRIES`, `LLM_MAX_RETRY_DELAY` con defaults anteriores; `OPENAI_API_KEY` o `ANTHROPIC_API_KEY` según proveedor. Valores numéricos inválidos se rechazan, no se reemplazan por defaults. dotenv no sobreescribe variables existentes. No imprimir configuración completa ni secretos. `.env.example` usa valores vacíos para credenciales y modelo.
