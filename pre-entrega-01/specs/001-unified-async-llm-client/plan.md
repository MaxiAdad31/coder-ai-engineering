# Implementation Plan: Unified Async LLM Client

**Branch**: `pre-entrega/01` | **Feature**: `001-unified-async-llm-client` | **Date**: 2026-12-16
**Spec**: [spec.md](spec.md), revisión 2 Approved, commit `bb0590e46233d4cf35d0b47bd46a39a79cd39ef1`.
**Estado**: diseño técnico ratificado; verificación de dependencias y modelos pendiente en etapa 07.

## Summary

Cliente Python 3.12 de texto, con Factory en AsyncLLMManager, adaptadores oficiales asíncronos, Pydantic v2, errores normalizados y reintentos centralizados. Sin memoria, fallback, frameworks de agentes ni servicios adicionales. El consumidor administra historial. El script demuestra la pregunta académica en ambos modos.

## Technical Context

- Language: Python 3.12; asyncio.
- Primary Dependencies: openai, anthropic, pydantic v2, python-dotenv; desarrollo pytest, pytest-asyncio, pytest-cov, Ruff. Versiones exactas y lock reproducible se resolverán instalando y probando en etapa 07; no se afirman verificadas.
- Storage: ninguno. Testing: offline con fakes/mocks, cuatro pruebas manuales reales. Target: macOS arm64 y CI Linux Python 3.12.
- Performance: entrega incremental, event loop no bloqueado; sin SLA de latencia. Timeout SDK 30 s configurable (no equivale a plazo total de operación).
- Constraints: cobertura de líneas ≥85%, secretos fuera de Git/logs, dos retries adicionales por defecto, sin retry tras emitir texto.

## Constitution Check

| Principio | Estado de diseño | Evidencia prevista |
|---|---|---|
| I Specification First | PASS | spec aprobada, matriz AC y tareas |
| II Test First & Traceability | PASS | Red-Green-Refactor, pruebas por AC |
| III Modularity & Simplicity | PASS | Factory, Adapter, DI; cuatro dependencias directas de runtime |
| IV Async & Type Safety | PASS | SDK async, Pydantic, async generators, cierre explícito |
| V Security & Resilience | PASS | SecretStr, errores seguros, retry único y acotado |
| VI Quality & Reproducibility | PASS | lock, README, CI, Ruff, cobertura y cuatro pruebas reales |

PASS corresponde al diseño, no a resultados ejecutados. Revisión posterior a diseño: mismos seis principios, sin excepciones propuestas. La Constitution local ratificada prevalece.

## Project Structure

```text
.github/workflows/pre-entrega-01-ci.yml
pre-entrega-01/
  llm_client/{__init__,schemas,config,base,manager,exceptions,resilience}.py
  llm_client/providers/{__init__,openai_client,anthropic_client}.py
  tests/test_{schemas,config,manager,openai_client,anthropic_client,streaming,resilience,main}.py
  main.py
  .env.example
  requirements.txt
  requirements-dev.txt
  pyproject.toml
  README.md
  specs/001-unified-async-llm-client/{spec,plan,research,data-model,quickstart,tasks}.md
  specs/001-unified-async-llm-client/contracts/client.md
```

## Phase 0 — Research

[research.md](research.md): decisiones y restricciones; comprobación SDK/modelos antes de pruebas reales.

## Phase 1 — Design & Contracts

[data-model.md](data-model.md), [contracts/client.md](contracts/client.md), [quickstart.md](quickstart.md). Manager valida y selecciona un adaptador por instancia; adaptador traduce mensajes y respuestas, clasifica excepciones SDK sin filtrar datos sensibles; manager decide retries y cierre de streams. El manager es dueño del adaptador y cierra una vez; DI transfiere propiedad explícitamente. No compartir una instancia cerrada. No se promete cierre concurrente con operaciones activas.

## Phase 2 — Tasks & implementation order

1. Entorno y pruebas de seguridad de configuración.
2. Schemas y config (Red-Green-Refactor).
3. Contrato, excepciones, Factory y adaptadores (pruebas offline primero).
4. Streaming y resiliencia, pruebas de cancelación/cierre y presupuesto.
5. Demo, README, CI y aceptación real.

## Traceability — acceptance to planned evidence

| AC | Prueba o evidencia prevista |
|---|---|
| 001–002 | test_manager: misma operación dos proveedores, rechazo desconocido |
| 003–005 | test_openai_client y test_anthropic_client: mapeo, modelo, historial, metadatos |
| 006 | test_manager: barrera y progreso concurrente |
| 007–009 | test_streaming: barreras, orden, cancelación y progreso concurrente |
| 010–013 | test_schemas/test_config/test_manager: entradas inválidas, límites y cero llamadas |
| 014–016 | test_resilience: transporte, timeout, presupuesto, errores permanentes |
| 017–018 | test_streaming: retry antes de texto, fallo parcial sin reinicio |
| 019–020 | test_manager/test_streaming: continuación, texto ausente |
| 021 | instalación limpia y README |
| 022 | cuatro pruebas reales autorizadas |
| 023 | test_main: errores seguros y cierre |
| 024 | test_streaming: aclose explícito |
| 025–027 | test_schemas/test_manager: modelo, timeout, retries, system |
| 028–030 | test_resilience: tasa ambigua, Retry-After, SDK sin retries |
| 031 | revisión schemas.py y test_schemas |

FR/NFR/SC se trazan a estos AC mediante spec.md; tareas deberán conservar referencias individuales. NFR-005/007/008/009/010/011/012: revisión de secretos, dependencias, evidencia TDD, aislamiento, CI, idioma y Git. SC-001–012: verificar todos antes de entrega.

## Quality gates

pytest offline, cobertura de llm_client y main ≥85%, Ruff, CI verde, instalación limpia, cuatro combinaciones reales con evidencia sin secretos, revisión humana del PR. No merge hasta superar gates. No se requiere informe académico aparte.

## Complexity Tracking

Ninguna excepción constitucional. Sin infraestructura extra. Riesgo pendiente: compatibilidad exacta SDK/modelos y acceso efectivo a APIs; no se declara integración exitosa todavía.
