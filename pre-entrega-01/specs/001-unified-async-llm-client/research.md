# Research — decisiones técnicas

Fecha: 2026-12-16. Base: program-summary.pdf pp. 10–14, spec revisión 2, Constitution v1.0.0 y nueve decisiones ratificadas. Este documento registra análisis de diseño, no una consulta web ni ejecución de SDK.

| Decisión | Justificación | Alternativa descartada |
|---|---|---|
| Factory + Adapter + DI | Contrato común y pruebas aisladas | SDK directo en main; framework adicional |
| OpenAI Chat Completions | Coincide con guía académica y roles textuales | Responses API, innecesaria para alcance |
| Anthropic Messages | SDK oficial y bloques de texto | HTTP manual |
| Pydantic v2 | Validación estricta y SecretStr | Diccionarios sin validación |
| Retry centralizado | Un único presupuesto verificable | Retry SDK + aplicación |
| AsyncGenerator[str,None] | Entrega incremental y aclose | Acumular respuesta completa |
| pytest + asyncio + cov + Ruff | TDD, cobertura y lint | Framework de pruebas más pesado |

## Compatibilidad de proveedores

OpenAI: `await client.chat.completions.create(...)`, streaming con `stream=True`, consumir `choices[0].delta.content` cuando exista; respuesta completa `choices[0].message.content`. Ignorar eventos sin texto; no inventar usage. Anthropic: `await client.messages.create(...)` para modo completo; `async with client.messages.stream(...)` y `async for` sobre `text_stream`; unir bloques textuales de respuesta completa en orden. System inicial se pasa como parámetro separado en Anthropic (unir múltiples instrucciones con separador explícito), en OpenAI se conserva la secuencia. Rechazar system intercalado para ambos y solicitudes sin mensajes conversacionales. No reordenar historial.

Temperatura general [0,2], Anthropic [0,1]. OpenAI: seleccionar modelo de Chat Completions que acepte temperature y el parámetro de límite de salida; preferir `max_completion_tokens` si el modelo/SDK lo admite. No asumir compatibilidad de modelos de razonamiento ni enviar parámetros incompatibles. Registrar matriz de los modelos concretos elegidos antes de pruebas reales; incompatibilidades conocidas se rechazan localmente, desconocidas se normalizan al recibir error. No fijar nombres de modelos sin comprobar acceso. No truncar temperatura/tokens.

## Resiliencia

SDK max_retries=0. Máximo 1 + max_retries intentos. Backoff base 1 s, 2 s, 4 s, limitado por max_retry_delay (10 s). Espera efectiva max(backoff, Retry-After válido); si la indicación supera el límite, terminar con error sin retry. Admitir segundos no negativos finitos y fecha HTTP válida; no usar espera inválida como evidencia de transitoriedad. Clasificar transporte/timeout y 5xx recuperables (incluido overload 529); autenticación 401/403, cuota explícita y 4xx permanentes no retry. 429 solo retry con evidencia positiva (código explícito de tasa temporal o indicación válida de espera, sin evidencia de cuota agotada); ambiguo no retry. Priorizar cuota explícita. No exponer cuerpo SDK, headers, credenciales ni mensajes en diagnóstico. No capturar BaseException ni convertir CancelledError/GeneratorExit en errores recuperables. Usar asyncio.sleep. SDK timeout limita operaciones de transporte; no garantiza duración total de stream. Riesgo de costos duplicados antes de emitir texto, sin garantía exactly-once.

## Verificaciones pendientes de ejecución

En etapa 07: instalar versiones compatibles Python 3.12, comprobar imports y firmas oficiales de las versiones instaladas, fijar dependencias directas y transitivas, registrar versiones. Antes de pruebas reales: verificar modelos habilitados y parámetros admitidos mediante documentación oficial de esos modelos y acceso de cuenta. Las credenciales están disponibles según el responsable; no se ha comprobado crédito ni realizado llamadas. No sustituir estas comprobaciones por supuestos. Referencias para consulta: https://github.com/openai/openai-python y https://github.com/anthropics/anthropic-sdk-python y https://docs.pydantic.dev/latest/ .
