# Tasks — Unified Async LLM Client

Branch: `pre-entrega/01` · Spec rev. 2 · Plan commit `867c4d9`.

Todas las tareas comienzan pendientes. Ejecutar Red → Green → Refactor por bloque; registrar comando y resultado real, no simular evidencia.

## Phase 1 — Setup

- [x] T001 Crear entorno Python 3.12, resolver locks y comprobar SDK (`scripts/setup-dev.sh`).

- [x] T002 Ejecutar smoke test offline y Ruff; configurar CI (`tests/test_environment.py`, `pyproject.toml`, workflow).

## Phase 2 — Foundational

- [ ] T003 RED: pruebas de schemas/config y errores seguros (AC-010, AC-011, AC-013, AC-025, AC-026, AC-031).

- [ ] T004 GREEN/REFACTOR: `llm_client/schemas.py`, `config.py`, `exceptions.py`; depende T003.

- [ ] T005 RED: pruebas del contrato abstracto y cierre idempotente; GREEN: `base.py`, exports; depende T004.

## US04 — Validación y configuración

- [ ] T006 [US04] RED: escribir pruebas en tests/test_{schemas, config, manager}.py (o evidencia manual cuando corresponda); depende T005.

  - AC-010 (FR-011): Given lista vacía, rol inválido, contenido vacío o tipo incorrecto, When se valida la solicitud, Then se rechaza sin llamadas externas.

  - AC-011 (FR-012, FR-013): Given temperatura fuera de [0,2] o no finita, o max_tokens no entero positivo, booleano o fraccionario, When se valida la configuración, Then se rechaza; los límites válidos se aceptan en el esquema general.

  - AC-012 (FR-014): Given una incompatibilidad conocida del modelo o proveedor, When se valida la solicitud, Then se rechaza sin ajustar parámetros ni llamar al proveedor.

  - AC-013 (FR-015): Given credencial ausente o vacía del proveedor elegido, When se crea el cliente, Then se informa el fallo sin llamada externa ni exposición del secreto.

  - AC-025 (FR-007): Given un modelo vacío o compuesto solo por espacios, When se valida la configuración, Then se rechaza antes de cualquier llamada externa.

  - AC-026 (FR-016, FR-019): Given timeout cero, negativo, no finito, booleano o no numérico, o reintentos negativos, fraccionarios o booleanos, When se valida la configuración, Then se rechaza sin llamadas externas; timeout positivo finito y reintentos enteros no negativos son válidos.

  - AC-027 (FR-004, FR-014): Given instrucciones system al inicio o en una posición conocida incompatible, When se valida la solicitud, Then se aceptan las iniciales compatibles y se rechazan las incompatibles sin llamadas externas ni reordenamiento silencioso.

  - AC-031 (NFR-004): Given los entregables candidatos, When se revisa schemas.py, Then contiene ChatMessage con role y content, ModelResponse y validación Pydantic de configuración.

- [ ] T007 [US04] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T006.

- [ ] T008 [US04] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T007.

## US01 — Selección y contrato

- [ ] T009 [US01] RED: escribir pruebas en tests/test_{manager}.py (o evidencia manual cuando corresponda); depende T008.

  - AC-001 (FR-001, FR-002): Given configuraciones válidas de ambos proveedores, When se crean dos clientes y se invoca la misma operación, Then cada uno usa exclusivamente su proveedor y el contrato común permanece idéntico.

  - AC-002 (FR-003): Given un proveedor desconocido, When se intenta crear el cliente, Then se rechaza la configuración sin llamadas externas.

- [ ] T010 [US01] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T009.

- [ ] T011 [US01] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T010.

## US02 — Generación completa y concurrencia

- [ ] T012 [US02] RED: escribir pruebas en tests/test_{openai_client, anthropic_client, manager}.py (o evidencia manual cuando corresponda); depende T011.

  - AC-003 (FR-004, FR-005, FR-006): Given mensajes válidos con historial e instrucciones de sistema, When se solicita generación completa a cada proveedor, Then se preserva su significado y se obtiene texto, proveedor, modelo, motivo de finalización y consumo cuando estén disponibles.

  - AC-004 (FR-007): Given un modelo explícito válido, When se genera texto, Then se solicita ese modelo sin sustituirlo silenciosamente.

  - AC-005 (FR-004, FR-006): Given dos solicitudes independientes y metadatos ausentes en una respuesta, When se ejecutan, Then no se incorpora historial de la primera en la segunda y los metadatos ausentes se representan como no disponibles, no como cero inventado.

  - AC-006 (FR-005, NFR-002): Given una operación externa simulada suspendida, When otra tarea asíncrona está lista, Then esta progresa antes de finalizar la generación.

- [ ] T013 [US02] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T012.

- [ ] T014 [US02] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T013.

## US03 — Streaming y ciclo de vida

- [ ] T015 [US03] RED: escribir pruebas en tests/test_{streaming}.py (o evidencia manual cuando corresponda); depende T014.

  - AC-007 (FR-008, FR-009): Given tres fragmentos separados por barreras, When se consume el generador asíncrono, Then el primero llega antes de liberar la siguiente barrera y los tres se entregan en orden, sin duplicaciones ni alteración del texto.

  - AC-008 (FR-010, NFR-006): Given un stream activo, When el consumidor cancela la tarea, Then se propaga la cancelación, se libera el recurso y no se emite más texto ni se reintenta.

  - AC-009 (FR-008, NFR-002): Given un stream esperando datos, When otra tarea está lista, Then esta progresa sin esperar el fin del stream.

  - AC-024 (FR-010, NFR-006): Given un stream activo, When el consumidor cierra explícitamente el generador, Then el cierre finaliza normalmente, libera recursos y no emite más texto ni reintenta.

- [ ] T016 [US03] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T015.

- [ ] T017 [US03] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T016.

## US05 — Resiliencia

- [ ] T018 [US05] RED: escribir pruebas en tests/test_{resilience, streaming, manager}.py (o evidencia manual cuando corresponda); depende T017.

  - AC-014 (FR-016, FR-019): Given un fallo transitorio de red o timeout seguido de éxito, When se genera texto con reintentos habilitados, Then se recupera dentro del presupuesto configurado con espera progresiva no bloqueante.

  - AC-015 (FR-017, FR-019): Given rate limiting transitorio persistente, When se agota el presupuesto por defecto, Then se realizan como máximo tres intentos totales y se informa un error normalizado; con cero reintentos solo hay un intento.

  - AC-016 (FR-018, FR-020): Given autenticación inválida, cuota agotada o solicitud permanentemente inválida, When falla la llamada, Then se comunica la categoría correspondiente sin reintentar ni revelar secretos.

  - AC-017 (FR-019, FR-021): Given un stream que falla transitoriamente antes de entregar texto, When existe presupuesto, Then puede recuperarse sin duplicar texto y respetando el mismo límite total.

  - AC-018 (FR-020, FR-021): Given un stream que ya entregó texto, When ocurre un fallo, Then se comunica una excepción de dominio, el consumidor conserva los fragmentos y no hay reinicio automático.

  - AC-019 (FR-022): Given una operación que termina con error controlado, When el consumidor captura la excepción y ejecuta otra solicitud válida, Then el flujo consumidor continúa y la nueva solicitud puede completarse si el servicio está disponible.

  - AC-020 (FR-006, FR-020): Given una respuesta completa o un stream finalizado sin texto utilizable, When se procesa el resultado, Then se informa un fallo de respuesta sin texto en lugar de presentar éxito ficticio.

  - AC-028 (FR-017, FR-019, FR-020): Given un error de tasa sin evidencia suficiente de transitoriedad, When se clasifica el fallo, Then se informa una excepción normalizada sin reintentos.

  - AC-029 (FR-019, FR-020): Given un fallo transitorio con indicación válida de espera, When se evalúa un reintento con presupuesto disponible, Then se respeta la espera dentro de los límites configurados o se informa el fallo sin reintentar prematuramente si no puede respetarse.

  - AC-030 (FR-019): Given reintentos internos del SDK y de la aplicación, When persiste un fallo transitorio, Then el total de intentos externos no supera uno más el presupuesto configurado.

- [ ] T019 [US05] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T018.

- [ ] T020 [US05] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T019.

## US06 — Demostración y entrega

- [ ] T021 [US06] RED: escribir pruebas en tests/test_{main}.py (o evidencia manual cuando corresponda); depende T020.

  - AC-021 (FR-023, NFR-001, NFR-011): Given un entorno limpio y .env.example, When se sigue el README y se configura únicamente el proveedor elegido, Then se puede iniciar la demostración sin editar código ni versionar credenciales.

  - AC-022 (FR-024): Given credenciales y modelos válidos de OpenAI y Anthropic, When se ejecuta main.py con cada proveedor, Then se demuestra «¿Qué es la entropía?» en modo completo y streaming: cuatro combinaciones verificadas manualmente, con evidencia sin secretos.

  - AC-023 (FR-020, FR-022, FR-024): Given un fallo esperado de proveedor, When se ejecuta la demostración, Then se presenta un diagnóstico controlado, sin traceback de error esperado ni secretos, y se gestiona el cierre de recursos.

- [ ] T022 [US06] GREEN: implementar comportamiento mínimo de los AC anteriores en módulos correspondientes del plan; depende T021.

- [ ] T023 [US06] REFACTOR: ejecutar pruebas del bloque y regresión, registrar evidencia; depende T022.

## Phase final — Quality & Delivery

- [ ] T024 Ejecutar pytest con cobertura ≥85%, Ruff y CI; verificar instalación limpia y secretos (NFR-001–012, SC-001–012).

- [ ] T025 Ejecutar cuatro pruebas reales autorizadas, con modelo compatible, 256 tokens y cero retries; registrar proveedor/modelo/modo/commit/resultado sin secretos (AC-022).

- [ ] T026 Actualizar README, quickstart, evidencia TDD, checklist de entrega y Draft PR; aprobación humana antes de merge.

## Dependencias

Orden secuencial por defecto. US04 completa validación antes de Factory; US02 implementa adaptadores completos antes de US03; US05 agrega retry centralizado. Para RED, usar fakes e inyección, nunca APIs reales. AC-021/022 son aceptación final, no tests RED obligatorios. Los tests de demo se escriben antes de main.py.

## Actualización de evidencias — 2026-12-16

Baseline de implementación: 6e8d292.

### Evidencias verificadas

- Python 3.12.16.
- pip check: PASS.
- Ruff: PASS, cero errores.
- Pytest: 38/38 PASS.
- Cobertura de líneas: 92.79%.
- Anthropic generación completa: PASS.
- Anthropic streaming: PASS.
- OpenAI catálogo de modelos: PASS.
- OpenAI generación completa: BLOCKED — crédito agotado.
- OpenAI streaming: BLOCKED — crédito agotado.

### Estado por bloque

| Tareas | Estado |
|---|---|
| T001 | Entorno local verificado |
| T002 | Smoke tests PASS; CI pendiente |
| T003-T008 | Implementado; evidencia parcial |
| T009-T011 | Implementado; evidencia parcial |
| T012-T014 | Implementado; integración parcial |
| T015-T017 | Implementado; integración parcial |
| T018-T020 | Implementado; INC-005 en corrección |
| T021-T023 | Implementado; demo ejecutada |
| T024 | Calidad local PASS; CI y revisión final pendientes |
| T025 | 2/4 pruebas reales exitosas |
| T026 | Documentación y entrega en curso |

### INC-005 — Clasificación de cuota agotada

- Requisitos: FR-018, FR-020.
- Aceptación: AC-016.
- Error original: HTTP 429, credit_balance_exhausted.
- Tipo original: insufficient_quota.
- Resultado anterior: rate_limit.
- Resultado requerido: quota, sin reintentos.
- Regresión: tests/test_quota_regression.py.
- Validación de la corrección: pendiente.

Los checkboxes originales se conservan hasta verificar
todos los criterios asociados a cada tarea.

## Evidencia final — 2026-12-17

### Baseline evaluada

- Branch: pre-entrega/01.
- Commit: 4dd84ee.
- Fix INC-005: 048efea.
- Python: 3.12.16.

### Quality Gates locales

- pip check: PASS.
- Ruff: PASS.
- Pytest: 46/46 PASS.
- Cobertura: 92.81% (objetivo >=85%).
- Duracion: 1.46 segundos.
- Warning asyncio: resuelto.
- Regresion INC-005: 8/8 PASS.

### Integraciones reales

| Proveedor | Modo | Resultado |
|---|---|---|
| Anthropic | Generacion completa | PASS |
| Anthropic | Streaming | PASS |
| OpenAI | Generacion completa | BLOCKED |
| OpenAI | Streaming | BLOCKED |

OpenAI: HTTP 429, credit_balance_exhausted,
insufficient_quota. Restriccion externa de facturacion.

### Incidencia INC-005

- FR-018, FR-020, AC-016.
- Correccion: commit 048efea.
- Regresion automatizada: PASS.
- Validacion real posterior: pendiente.

### Estado de entrega

- T001-T002: completadas.
- T003-T023: implementadas; evidencia parcial.
- T024: calidad local PASS; CI y reproducibilidad pendientes.
- T025: 2/4 pruebas reales.
- T026: documentacion publicada; aprobacion pendiente.

Estado: Release Candidate.

No se autoriza merge definitivo hasta cumplir los
Quality Gates constitucionales y registrar aprobacion humana.

## Actualizacion CI — 2026-12-17

- Commit validado: a732be0.
- T002: CI configurado y validado.
- T024: controles locales y CI exitosos.
- INC-006: CLOSED.
- T025: integracion real 2/4; OpenAI pendiente.
- T026: cierre y publicacion pendientes.

La instalacion limpia, seguridad y aprobacion final
requieren evidencia adicional.

## Cierre academico RC - 2026-12-17

- T001-T002: completadas.
- T003-T023: implementadas; aceptacion y
  trazabilidad individual parcialmente acreditadas.
- T024: calidad local, CI, instalacion limpia
  y revision de seguridad PASS.
- T025: integracion real 2/4; OpenAI pendiente.
- T026: acta generada; publicacion RC pendiente.

Evidencia: docs/delivery-closure.md.
No se cierran criterios sin evidencia suficiente.
