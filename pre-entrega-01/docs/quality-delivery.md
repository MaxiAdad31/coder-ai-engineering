# Quality & Delivery — registro de evidencia

Fecha: 2026-12-16. Baseline funcional: bb0590e. Diseño: 867c4d9. Entorno: e6b2da6. Commit de implementación: pendiente de registrar.

## Integración real (salidas reportadas por el alumno)

| Caso | Modelo | Resultado | Evidencia |
|---|---|---|---|
| AC-022 OpenAI completo | gpt-4o-mini | BLOCKED | LLM operation failed: rate_limit |
| AC-022 OpenAI streaming | gpt-4o-mini | BLOCKED | LLM operation failed: rate_limit |
| AC-022 Anthropic completo | claude-haiku-4-5-20251001 | PASS | Texto sobre entropía |
| AC-022 Anthropic streaming | claude-haiku-4-5-20251001 | PASS | Texto sobre entropía; incrementalidad temporal no medida |
| AC-023 error controlado | OpenAI | Parcial | Diagnóstico sin traceback y continuación al segundo modo; cierre no observado |

Catálogos de ambos proveedores accesibles. No se conoce la causa original del rate limit. Respuestas Anthropic aparentemente truncadas; motivo no registrado.

## Trazabilidad de pruebas candidatas

| Tareas | AC | Evidencia a revisar |
|---|---|---|
| T001–002 | 021 | setup-dev, test_environment, CI |
| T003–008 | 010–013,025–027,031 | test_schemas, test_config, test_manager; verificar cada escenario |
| T009–011 | 001–002 | test_manager, test_schemas |
| T012–014 | 003–006 | test_providers, test_manager; concurrencia por comprobar |
| T015–017 | 007–009,024 | test_manager, test_providers; barreras y cancelación por comprobar |
| T018–020 | 014–020,028–030 | test_resilience, test_manager; verificar cada escenario |
| T021–023 | 021–023 | test_main y ejecución manual |
| T024 | NFR y SC | quality-gates, instalación limpia, CI, revisión de secretos |
| T025 | 022 | matriz real anterior, 2/4 |
| T026 | entrega | README, tareas, evidencias, aprobación |

La tabla asigna fuentes candidatas; no certifica que todos los escenarios tengan pruebas suficientes. RED inicial por importación/lint no demuestra RED funcional.

## Pendientes de cierre

- [ ] Registrar salida completa de quality-gates y commit evaluado.
- [ ] Resolver OpenAI y repetir ambos modos.
- [ ] Revisar AC individualmente y completar pruebas faltantes.
- [ ] Verificar CI Linux e instalación limpia.
- [ ] Revisar secretos, actualizar tasks.md solo con evidencia y aprobar PR.

Estado: candidato, no certificado. No asignar calificación definitiva sin evidencias.

## INC-006 — Diferencia de clasificación de imports en CI

**Fecha:** 17/12/2026

**Detección:** GitHub Actions — job quality.

**Error:** Ruff I001 en `tests/test_config.py` y `tests/test_resilience.py`.

**Causa directa:** ordenamiento incorrecto de imports según la clasificación aplicada por Ruff en CI.

**Causa probable:** clasificación implícita de módulos first-party, dependiente del entorno.

**Corrección:**

- Configuración explícita de `known-first-party` en `pyproject.toml`.
- Ordenamiento de imports mediante Ruff.
- Actualización de las versiones de GitHub Actions.
- Eliminación del mecanismo temporal de ejecución parcial de pruebas.

**Impacto funcional:** no se modifica la lógica de negocio ni los contratos del cliente LLM.

**Estado:** corrección propuesta, pendiente de validación local y CI.

**Criterios de cierre:**

- Ruff sin errores.
- 46 pruebas automatizadas exitosas.
- Cobertura igual o superior al 85%.
- GitHub Actions exitoso.

## Cierre INC-006 — 2026-12-17

- Commit validado: a732be0.
- Dependencias: PASS.
- Ruff: PASS.
- Pytest: 46/46 PASS.
- Cobertura local: >=85%.
- GitHub Actions: Succeeded.
- Estado INC-006: CLOSED.

## Cierre academico RC - 2026-12-17

- Instalacion limpia: PASS.
- Revision de seguridad: PASS.
- CI: PASS en a732be0.
- Pruebas automatizadas: 46/46.
- Ultima cobertura medida: 92.81%.
- OpenAI: pendiente de aceptacion real.
- Estado: Release Candidate.

Acta: docs/delivery-closure.md.
