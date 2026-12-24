# Specification Quality Checklist: Technical Entity Extraction Pipeline (002-validated-pipeline)

**Purpose**: Validate specification completeness and quality before proceeding to planning
**Created**: 2026-12-24
**Updated**: 2026-12-24 — revisión definitiva (iteración 4) de la Specification v1.0.0, ratificada
**Feature**: [spec.md](../spec.md)
**Fuentes**: PRD v1.0.1 (corrección editorial OBS-15 de la v1.0) · Constitution v1.0.0

**Alcance de esta revisión**: calidad **documental** de la especificación. Un `[x]` indica que el requisito está escrito de forma completa, trazable y verificable, con la evidencia indicada. **No** indica que el comportamiento esté implementado ni que una prueba del producto haya pasado. No existe implementación: CA-01 a CA-13 y SC-001 a SC-012 permanecen en **NOT_RUN**. Tampoco se declaran cobertura, pruebas funcionales ni CI completados.

**Tipos de evidencia**:

- *Programática*: verificada por un validador reproducible ejecutado fuera del repositorio sobre los archivos finales.
- *Semántica*: verificada por revisión de lectura.

La coincidencia de identificadores no se interpreta como cumplimiento semántico.

## Historial de iteraciones

| Iteración | Versión | Resultado |
|---|---|---|
| 1 | 0.1.0 | Dos marcadores `[NEEDS CLARIFICATION]` (Q1 y Q2) |
| 2 | 0.2.0 | D21 y D22 resuelven Q1 y Q2; se incorporan D23 a D25. La auditoría independiente detectó afirmaciones incorrectas, corregidas en la iteración 3 |
| 3 | 0.3.0 | Se incorporan D26, D27 y OBS-07 a OBS-14; 21 controles programáticos en PASS |
| 4 | 1.0.0 | Se incorporan OBS-15 (PRD v1.0.1) y OBS-16 (US-005 2a y 2b); el responsable ratifica la especificación; 29 controles programáticos en PASS |

### Afirmaciones de la iteración 2 corregidas en la iteración 3

- La regla «reintentos = llamadas − 1» se corrigió a `max(0, llamadas − 1)` por entrada, sobre llamadas efectivamente iniciadas (OBS-07).
- La cancelación tenía una fila única sin conteos históricos. Ahora tiene cinco variantes, R18a a R18e (OBS-08).
- La detección de fuera de dominio no cubría el tercer intento. Se agregó R17d (OBS-09).
- SC-003 exigía un objeto de extracción para el texto fuera de dominio (OBS-10).
- FR-034 exigía campos inaplicables (OBS-11).
- US-006 esc. 4 garantizaba la recuperación (OBS-12).
- Con concurrencia 1 se exigía un máximo de 1 aun sin llamadas (OBS-13).
- FR-033 (P0) incluía la concurrencia del lote (OBS-14).
- Había referencias a la fila genérica de dominio y a la fila única de cancelación, que ya no existían.

### Resoluciones de la iteración 4

- **OBS-15**: el PRD §5 convertía en recuperable cualquier error devuelto como dato.
  - El PRD v1.0.1 establece que ese error se tipa, se clasifica según su naturaleza y que solo los recuperables activan una nueva generación o reintento.
  - Queda alineado con el Principio VI de la Constitution, con OBS-02, con FR-027 y con R19.
  - El PRD registra la corrección con su fecha (2026-12-24), conserva la fecha de ratificación original (2026-12-22) y no modifica RF-001 a RF-011, CA-01 a CA-13 ni D14 a D17.
- **OBS-16**: el escenario 2 de US-005 se desdobla en dos.
  - 2a: dos llamadas y un reintento, compatible con R9.
  - 2b: tres llamadas y dos reintentos, compatible con R10.
  - Se actualizaron SC-010, la matriz y la cobertura de CA-07 y CA-08. No se requirieron FR nuevos.
- **Ratificación**: Maximiliano Andrés Adad ratificó la Specification v1.0.0 el 2026-12-24.

## Content Quality

- [x] No implementation details (languages, frameworks, APIs). *Semántica*: las tecnologías ratificadas solo aparecen como referencia. `asyncio.CancelledError` reproduce literalmente la decisión D26.
- [x] Focused on user value and business needs. *Semántica*.
- [x] Written for non-technical stakeholders. *Semántica*.
- [x] All mandatory sections completed. *Semántica*.

## Requirement Completeness

- [x] No [NEEDS CLARIFICATION] markers remain. *Programática*: control 9.
- [x] Requirements are testable and unambiguous. *Semántica*.
- [x] Success criteria are measurable. *Semántica* y *programática*: controles 10 a 16 y 22.
- [x] Success criteria are technology-agnostic. *Semántica*.
- [x] All acceptance scenarios are defined. *Semántica*.
- [x] Edge cases are identified. *Semántica*.
- [x] Scope is clearly bounded. *Semántica*.
- [x] Dependencies and assumptions identified. *Semántica*.

## Feature Readiness

- [x] All functional requirements have clear acceptance criteria. *Semántica*.
- [x] User scenarios cover primary flows. *Semántica*.
- [x] Measurable outcomes defined in Success Criteria. Definidos; su cumplimiento está en NOT_RUN.
- [x] No implementation details leak into specification. *Semántica*.

## Controles programáticos (iteración 4)

Resultado sobre los archivos finales: **29 controles ejecutados, 29 PASS, 0 FAIL**.

| # | Control | Resultado | Evidencia |
|---|---|---|---|
| 1–3 | FR, NFR y SC únicos | PASS | 44, 10 y 12 definiciones, sin duplicados |
| 4 | Numeración correlativa | PASS | FR 1..44, NFR 1..10, SC 1..12 |
| 5–7 | RF-001..011, CA-01..13, US-001..006 | PASS | Ninguno faltante |
| 8 | D14–D17 y D21–D27; D21–D27 en Clarifications | PASS | Ninguno faltante |
| 9 | Sin `NEEDS CLARIFICATION` | PASS | 0 apariciones |
| 10 | `max(0, llamadas − 1)` en filas con conteo fijo | PASS | 26 de 26; R19 no tiene conteo fijo |
| 11–12 | Sin negativos; ninguna entrada con más de 3 llamadas | PASS | — |
| 13 | R17a–R17d | PASS | (0,0), (1,0), (2,1), (3,2) |
| 14 | R18a–R18e | PASS | (0,0), (1,0), (1,0), (2,1), (3,2) |
| 15 | CA-12 | PASS | 5 llamadas, reintentos sumados por entrada = 1, máximo exactamente 2, orden A, B, C, D; coincide con PRD §6 |
| 16 | Escenario D25 | PASS | 4 salidas, 3 éxitos, error en B, 3 llamadas, 0 reintentos |
| 17 | Sin referencias rotas (spec y checklist) | PASS | 0 rotas |
| 18 | Sin espacios finales (spec, checklist y PRD) | PASS | 0 líneas |
| 19 | SHA-256 del PRD igual al registrado en la spec; Constitution íntegra | PASS | Hashes coincidentes |
| 20 | Versión 1.0.0, estado Ratified, fecha y responsable; sin declaraciones de aprobación pendiente | PASS | Encabezado |
| 21 | OBS-07..OBS-16 en Clarifications | PASS | Tabla de ajustes |
| 22 | US-005 2a (R9 = 2/1) y 2b (R10 = 3/2); sin referencias al escenario 2 antiguo | PASS | Escenarios y filas |
| 23 | Cancelación sin llamadas ni reintentos nuevos | PASS | R18a–R18e, FR-026, FR-044 |
| 24 | 44 FR, 10 NFR, 12 SC, 27 filas R, 26 con conteo fijo | PASS | Cantidades ratificadas |
| 25 | Filas RF, CA y D14–D17 del PRD idénticas a la v1.0 | PASS | 28 filas idénticas |
| 26 | Regla OBS-15 sustituida; versión y registro 1.0.1; diff acotado | PASS | 2 líneas reemplazadas más el registro de corrección |
| 27 | Plantillas, scripts, skills, Constitution, pre-entrega-01 y workflows sin cambios | PASS | `git status` vacío en esas rutas |
| 28 | Sin secretos ni rutas personales | PASS | 0 hallazgos |
| 29 | CA y SC en NOT_RUN | PASS | Tablas de estado |

**Alcance de los controles**:

- Los controles 5 a 8 verifican que los identificadores estén presentes, no que se traten correctamente.
- Los controles 15, 16 y 22 verifican frases y conteos del documento, no la ejecución de escenarios.

## Revisión semántica (iteración 4)

- [x] Consistencia entre PRD v1.0.1, Constitution v1.0.0 y Specification v1.0.0.
  - La §5 del PRD, el Principio VI, FR-027 y R19 coinciden: el error devuelto como dato se tipa y se clasifica según su naturaleza.
  - No existe incompatibilidad normativa que requiera enmendar la Constitution. Su referencia al PRD v1.0 es histórica.
- [x] Clasificación de errores.
  - Recuperables: salida inválida, truncamiento, timeout, límite temporal e indisponibilidad transitoria.
  - Definitivos: entrada inválida, configuración inválida, autenticación, cuota agotada, rechazo explícito y fuera de dominio.
  - La cancelación no es una categoría de error.
- [x] Observabilidad ante recuperación en el segundo intento (2a) y en el tercero (2b): se registran llamadas, reintentos, motivos, resultados, validación, estado final y duración, con sanitización.
- [x] Independencia de P0 respecto de P1: FR-033 no depende del lote; la concurrencia está en FR-041 y FR-043.
- [x] Sin cambios de alcance. RF-001 a RF-011 y CA-01 a CA-13 no cambian; no hay funcionalidades fuera del PRD §8.
- [x] Decisiones técnicas pendientes de la prueba de concepto preservadas: versiones, modelos, timeout, tokens de salida, mecanismo de dominio, observación de metadatos, valor de concurrencia, mecanismo de cancelación de operaciones en curso, herramienta de bloqueo y plugin asíncrono.
- [x] D14 a D17 y D21 a D27, y OBS-07 a OBS-16, aplicados sin contradicciones.

## Consistencia con los diez principios constitucionales (documental, semántica)

| Principio | Estado documental | Referencia en spec |
|---|---|---|
| I. Spec Driven Development | Consistente | Trazabilidad RF/CA/Dxx/OBS; corrección de alcance cero registrada en el PRD v1.0.1 |
| II. Arquitectura modular y simplicidad | Consistente | NFR-010 |
| III. Contratos, tipado y LCEL | Consistente | FR-001–FR-019 |
| IV. Asincronía | Consistente | FR-026, FR-036–FR-044 |
| V. Independencia de proveedores | Consistente | FR-029–FR-033 |
| VI. Resiliencia explícita | Consistente | FR-020–FR-028; R1–R20; FR-027 alineado por OBS-15 |
| VII. Seguridad y privacidad | Consistente | FR-017, FR-035; NFR-003, NFR-004 |
| VIII. Observabilidad | Consistente | FR-034 (OBS-11); US-005 2a y 2b (OBS-16) |
| IX. Testing y calidad | Consistente | NFR-008; SC-012 |
| X. Reproducibilidad | Consistente | NFR-007, NFR-009; SC-011 |

## Constitution Check G1–G10 — columna «Diseño», evaluado en etapa de especificación

`plan.md` no existe todavía; los gates que dependen de él conservan su estado.

| Gate | Estado en etapa spec | Justificación |
|---|---|---|
| G1 | PASS (parte spec) · NOT_RUN (parte plan) | La spec cita RF/CA/Dxx y no incluye nada fuera de alcance |
| G2–G10 | PLANNED | Se completan en `/speckit-plan` |

## Estado de ejecución real

| Ámbito | Estado |
|---|---|
| CA-01 a CA-13 | NOT_RUN |
| SC-001 a SC-012 | NOT_RUN |
| Pruebas reales por proveedor (CA-11, SC-003, SC-004) | NOT_RUN |
| Implementación, cobertura, pruebas funcionales y CI del producto | No iniciados |

## Preparación para `/speckit-plan`

- [x] Specification v1.0.0 ratificada por el responsable el 2026-12-24.
- [x] Sin aclaraciones funcionales pendientes.
- [x] La feature activa `002-validated-pipeline` resuelve a `specs/002-validated-pipeline/`.
- [x] Las fuentes ratificadas están disponibles: PRD v1.0.1 y Constitution v1.0.0.

## Hallazgos pendientes

- Ningún hallazgo documental bloqueante.
- Riesgos para el diseño, que no son defectos de la spec:
  - distinguir *cuota agotada* de *límite temporal* por proveedor;
  - observar la causa de finalización con ambos proveedores;
  - consumo remoto posible tras una cancelación local (D26);
  - detectar el dominio sin agregar llamadas (D22).

## Notes

- Iteración 4: todos los ítems de calidad documental pasan con evidencia programática o semántica declarada.
- La calidad documental aprobada no implica comportamientos del producto verificados; estos permanecen en NOT_RUN.
- Items marked incomplete require spec updates before `/speckit-clarify` or `/speckit-plan`
