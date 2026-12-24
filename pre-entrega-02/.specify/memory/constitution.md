<!--
SYNC IMPACT REPORT
- Versión: sin versión (plantilla) → 1.0.0. Adopción inicial y primera ratificación efectiva
  (D18), ratificada por el responsable del proyecto el 2026-12-24.
- Principios (10): I. Spec Driven Development · II. Arquitectura modular y simplicidad ·
  III. Contratos de datos, tipado y composición LCEL · IV. Asincronía como principio de diseño ·
  V. Independencia de proveedores · VI. Resiliencia explícita · VII. Seguridad y privacidad ·
  VIII. Observabilidad · IX. Testing y calidad automatizada ·
  X. Reproducibilidad y experiencia del evaluador.
- Secciones agregadas: "Alcance y restricciones técnicas", "Flujo de desarrollo y quality
  gates" (Constitution Check progresivo G1 a G10), "Governance".
- Ajustes de arquitectura incorporados antes de ratificar:
  OBS-01 criterio de abstracción por necesidad concreta (Principio II);
  OBS-02 errores tipados y clasificados por naturaleza (Principio VI);
  OBS-03 TDD RED-GREEN-REFACTOR con evidencia reproducible, sin commits en RED (Principio IX);
  OBS-04 Constitution Check progresivo por etapa con estados PASS, FAIL, PLANNED,
         NOT_APPLICABLE y NOT_RUN;
  OBS-05 excepción permanente de aislamiento para .github/workflows/pre-entrega-02-ci.yml;
  OBS-06 composición LCEL explícita (Principio III).
- Decisiones de gobernanza: D18 ratificación de 1.0.0; D19 se conserva este informe;
  D20 se preservan las plantillas originales de Spec Kit.
- Impacto sobre plantillas (todas preservadas sin modificar, D20):
  .specify/templates/tasks-template.md: su indicación genérica "Tests are OPTIONAL" queda
    subordinada al Principio IX; /speckit-tasks DEBE generar pruebas y tareas TDD donde
    corresponda y /speckit-analyze DEBE verificarlo.
  .specify/templates/plan-template.md: /speckit-plan completa "Constitution Check" con los
    gates G1 a G10 en su columna de diseño.
  .specify/templates/spec-template.md y checklist-template.md: compatibles, sin impacto.
- Compatibilidad con artefactos posteriores: spec, plan, tasks, analyze e implement leen esta
  Constitution en tiempo de ejecución; ninguna regla exige artefactos aún inexistentes en
  etapas previas a su creación.
-->

# Constitution — Technical Entity Extraction Pipeline

Proyecto: AI Engineering · Pre-entrega 02 · Raíz SDD `pre-entrega-02/` ·
Fuente de alcance: `docs/prd.md` (PRD v1.0 ratificado el 2026-12-22).

Convención normativa (RFC 2119): **DEBE** = MUST, **NO DEBE** = MUST NOT,
**DEBERÍA** = SHOULD, **PUEDE** = MAY. Cada principio declara su mecanismo de verificación.
Los identificadores RF-xxx, CA-xx y Dxx refieren al PRD; D18 a D20 son decisiones de
gobernanza de esta Constitution.

## Core Principles

### I. Spec Driven Development

- Toda implementación DEBE estar respaldada por artefactos SDD aprobados en la cadena
  PRD → `spec.md` → `plan.md` → `tasks.md` → tests → código.
- Cada requisito de `spec.md` DEBE citar el RF-xxx, CA-xx o Dxx del PRD que lo origina.
  Cada tarea DEBE citar el requisito que implementa. Cada test DEBE identificar el CA-xx
  o requisito que verifica.
- NO DEBE incorporarse funcionalidad sin trazabilidad al PRD. Lo excluido por el PRD §8
  (API web, interfaz gráfica, persistencia, agentes, RAG, cambio automático de proveedor,
  streaming de objetos parciales) NO DEBE implementarse.
- Un cambio de alcance DEBE registrarse primero como nueva versión del PRD aprobada por el
  responsable y luego propagarse a spec, plan y tasks. NO DEBE resolverse solo en código.

**Verificación**: matriz de trazabilidad RF/CA → requisitos → tareas → tests; los 11 RF y
los 13 CA tienen al menos una tarea y una evidencia (test automatizado o registro de prueba
real). `/speckit-analyze` sin hallazgos CRITICAL antes de `/speckit-implement`.

**Justificación**: la evaluación exige demostrar que el producto responde a la consigna y
a las decisiones ratificadas, no a funcionalidad especulativa.

### II. Arquitectura modular y simplicidad

- El código DEBE separar responsabilidades en módulos cohesivos y con bajo acoplamiento.
  Como mínimo, el esquema vive en `schemas.py` y la composición de la cadena en `chain.py`
  (RF-005). Configuración, adaptación de proveedores, errores y logging DEBEN residir fuera
  de `schemas.py`.
- `schemas.py` NO DEBE depender de proveedores, SDKs ni configuración. Las particularidades
  de cada proveedor NO DEBEN filtrarse a la función pública ni al esquema.
- SOLID, DRY, KISS y YAGNI se aplican de forma pragmática. Toda abstracción adicional DEBE
  responder a una necesidad concreta de separación de responsabilidades, reutilización,
  testabilidad, aislamiento de dependencias o cumplimiento del PRD. Las abstracciones
  especulativas NO DEBEN incorporarse.
- El código de `pre-entrega-02/` NO DEBE importar, enlazar ni modificar código de
  `pre-entrega-01/`. Los patrones del módulo 1 PUEDEN reutilizarse reescribiéndolos (RF-007).

**Verificación**: Constitution Check del plan; búsqueda automatizada de imports hacia
`pre-entrega-01`/`llm_client` con resultado vacío; cada abstracción adicional declara en el
plan la necesidad concreta que atiende.

**Justificación**: un diseño pequeño y legible es evaluable y mantenible; la independencia
preserva la entrega 01 ya aprobada.

### III. Contratos de datos, tipado y composición LCEL

- El producto DEBE usar Python 3.12 y Pydantic v2. Toda función, método y atributo público
  DEBE tener anotaciones de tipo completas.
- La función pública DEBE ser `async def process_text(text: str)` y DEBE devolver un objeto
  Pydantic validado o un error tipado e identificable por categoría.
- La entrada DEBE validarse antes de invocar al proveedor: rechazar tipos distintos de `str`,
  cadena vacía, solo espacios y más de 10.000 caracteres, midiendo la longitud original antes
  de recortar (CA-01).
- El esquema de salida DEBE contener exactamente `tecnologias`, `nivel_de_criticidad` y
  `resumen_tecnico`, rechazando campos adicionales, ausentes y nulos:
  - `tecnologias`: lista sin elementos vacíos; recortar espacios y deduplicar sin distinguir
    mayúsculas, conservando nombre y orden de la primera aparición (RF-002, D14); se admite `[]`.
  - `nivel_de_criticidad`: enum cerrado `baja` | `media` | `alta`.
  - `resumen_tecnico`: entre 10 y 500 caracteres inclusive tras recortar espacios.
- La política de criticidad del PRD §3 DEBE ser una sola fuente aplicada igual en el prompt,
  la especificación y las pruebas (RF-003). Si coinciden varios niveles, DEBE elegirse el
  mayor con evidencia explícita en el texto (D15).
- El producto DEBE aceptar texto en español e inglés y resumir en español, conservando el
  impacto y la incertidumbre del original (RF-004).
- La cadena DEBE expresarse en LangChain Expression Language (RF-005):
  - El prompt DEBE ser un `ChatPromptTemplate` modular con roles separados de sistema y
    usuario, variables de entrada e instrucciones de extracción y formato.
  - La composición DEBE usar el operador pipe, con la forma conceptual
    `prompt | model.with_structured_output(Schema)`.
  - PUEDEN agregarse componentes necesarios para validación, normalización, observación de
    metadatos y resiliencia, siempre que la composición siga siendo declarativa y el contrato
    público no cambie.
- Ninguna señal interna (p. ej., clasificación de dominio) DEBE aparecer en los tres campos
  públicos.
- La validez estructural (el objeto cumple el esquema) y la fidelidad semántica (el contenido
  refleja el texto sin inventar causas, productos ni consecuencias) DEBEN verificarse por
  separado. Una salida válida en forma NO DEBE declararse correcta sin evidencia semántica.

**Verificación**: tests de límites del esquema y de la entrada (CA-01, CA-06); revisión de la
composición, roles, variables e instrucciones de `chain.py`; mypy sin errores; ejemplos
etiquetados y revisión de respuestas reales para la fidelidad (CA-02 a CA-05, CA-11).

**Justificación**: el contrato ratificado es la interfaz que el consumidor y el evaluador
usan; la composición LCEL explícita es criterio de evaluación (30 % de la rúbrica).

### IV. Asincronía como principio de diseño

- Todo el camino de procesamiento DEBE ser `async`/`await`. El procesamiento individual DEBE
  ejecutar la cadena con `.ainvoke()` (RF-001).
- El procesamiento por lotes (P1, después del flujo individual) DEBE usar `.abatch()` con un
  límite de concurrencia configurable, conservar el orden de entrada y entregar resultado o
  error por elemento, sin repetir los exitosos (RF-009, RF-010, D17).
- El timeout por llamada DEBE ser configurable. Su valor por defecto se fija en el diseño
  técnico tras la prueba de concepto.
- La cancelación del consumidor DEBE propagarse: `asyncio.CancelledError` NO DEBE capturarse
  sin relanzarse ni convertirse en otro error, y NO DEBEN iniciarse llamadas nuevas tras
  la cancelación (CA-10).
- El fallo de un elemento de un lote NO DEBE afectar a los demás.
- El event loop NO DEBE bloquearse con E/S síncrona ni esperas bloqueantes en el camino
  asíncrono.
- La concurrencia DEBE demostrarse con CA-12: cuatro entradas, concurrencia máxima dos,
  exactamente cinco llamadas, tres éxitos, un error, un único reintento, máximo de llamadas
  simultáneas exactamente dos y salida en orden A, B, C, D. La demostración DEBE mostrar
  duración individual y total, intentos por entrada y máximo de simultaneidad (RF-011).
- Las pruebas de concurrencia DEBEN ser deterministas: contador de operaciones activas y
  barreras o eventos de sincronización. NO DEBEN usar umbrales de tiempo dependientes del
  hardware.

**Verificación**: tests asíncronos de CA-10 y CA-12 con respuestas simuladas; revisión de
código del camino asíncrono.

**Justificación**: la devolución docente prioriza la ejecución asíncrona; medir con
sincronización explícita evita pruebas frágiles.

### V. Independencia de proveedores

- El producto DEBE soportar ChatOpenAI y ChatAnthropic, seleccionados por configuración
  documentada en `.env.example` (RF-007).
- Ambos proveedores DEBEN cumplir el mismo contrato público; el consumidor NO DEBE cambiar
  código al cambiar de proveedor.
- Las diferencias de cada proveedor (causa de finalización, clases de error, metadatos)
  DEBEN aislarse en una frontera de adaptación y traducirse a categorías comunes.
- Solo DEBE exigirse la credencial del proveedor seleccionado; la ausencia de la otra NO DEBE
  impedir el arranque.
- NO DEBE existir fallback ni cambio automático de proveedor.

**Verificación**: tests de configuración con una sola clave por proveedor; tests de
traducción de errores por proveedor con dobles; CA-11 ejecutado y registrado por proveedor.

**Justificación**: el PRD exige cambiar de proveedor sin cambiar el contrato y reproducir
con una sola clave.

### VI. Resiliencia explícita

- Cada entrada DEBE tener como máximo tres intentos totales, incluida la primera llamada.
  Los reintentos internos del SDK DEBEN neutralizarse para que el total observado de llamadas
  al proveedor nunca supere tres por entrada.
- El reintento DEBE implementarse con `.with_retry()` sobre el tramo de la cadena que incluye
  generación y validación, con espera exponencial y variación aleatoria (jitter) (RF-006).
- Todo error DEBE representarse como error tipado y clasificarse según su naturaleza.
  Únicamente los errores recuperables DEBEN activar la estrategia de reintento:

  | Categoría | Clasificación | Tratamiento |
  |---|---|---|
  | Validación de entrada | Definitiva | Rechazo antes de invocar al proveedor; sin reintento |
  | Validación de salida del modelo (JSON mal formado, campo ausente o extra, nulo, enum inválido, límites) | Recuperable | Nueva generación dentro del presupuesto |
  | Salida truncada por límite | Recuperable | Descartar y regenerar, con margen adicional cuando sea viable |
  | Error temporal del proveedor (timeout, límite temporal de solicitudes, indisponibilidad transitoria) | Recuperable | Reintento dentro del presupuesto |
  | Autenticación inválida | Definitiva | Error identificable; sin reintento |
  | Cuota agotada | Definitiva | Error identificable; sin reintento |
  | Rechazo explícito del proveedor | Definitivo | Error identificable; sin reintento |
  | Texto fuera de dominio | Definitivo | Error de dominio; sin reintento |
  | Cancelación del consumidor | No reintentable | Propagación inmediata |

- Un error de validación de salida DEBE provocar una generación nueva; NO DEBE reanalizarse
  el mismo JSON como estrategia de recuperación.
- La causa de finalización del proveedor DEBE inspeccionarse antes de aceptar una respuesta.
- Si el adaptador devuelve un error como dato, DEBE transformarse en un error tipado y
  clasificarse según su naturaleza dentro del tramo cubierto por el reintento; NO DEBE
  tratarse automáticamente como recuperable.
- Ningún resultado parcial DEBE devolverse como válido. Al agotar el presupuesto DEBE
  devolverse un error final con causa sanitizada y cantidad de intentos.

**Verificación**: tests con respuestas simuladas para CA-07 (dos llamadas, un reintento),
CA-08 (tres llamadas, dos reintentos, error final sin datos parciales), CA-09 (cero
reintentos) y CA-10; tests de clasificación por categoría, incluidos errores devueltos como
dato; la prueba de concepto documenta por proveedor la observabilidad de errores de parsing
y metadatos de corte antes de cerrar el diseño.

**Justificación**: el criterio de resiliencia pesa 25 % de la rúbrica; reintentar errores
definitivos o multiplicar reintentos ocultos produce costos y comportamientos no verificables.

### VII. Seguridad y privacidad

- Los secretos DEBEN leerse de variables de entorno. Archivos `.env` y credenciales NO DEBEN
  versionarse; `.env.example` DEBE contener solo nombres de variables y valores no sensibles.
- Los logs, mensajes de error y excepciones propagadas NO DEBEN contener el texto de entrada,
  respuestas crudas del modelo ni secretos. Las excepciones de terceros DEBEN sanitizarse
  antes de exponerse.
- Las instrucciones del sistema y el texto a analizar DEBEN viajar en mensajes con roles
  separados; el texto del usuario DEBE insertarse como variable del prompt, nunca
  concatenarse en las instrucciones.
- Las instrucciones incrustadas en el texto DEBEN tratarse como datos: no alteran reglas de
  extracción, esquema ni política de criticidad (D16). Una palabra como "crítico" dentro de
  una orden incrustada NO DEBE acreditar un incidente.

**Verificación**: tests que inyectan valores centinela en entrada, respuesta y credencial y
comprueban su ausencia en logs y errores (CA-09); test de instrucción incrustada (CA-05);
`git check-ignore` y revisión de secretos antes de cada commit.

**Justificación**: el producto procesa logs potencialmente sensibles y es objetivo natural
de inyección de instrucciones.

### VIII. Observabilidad

- Cada procesamiento DEBE registrar eventos estructurados con: inicio, identificador de
  operación, proveedor, número de intento, resultado de validación, motivo de reintento o
  recuperación, duración y estado final (RF-008).
- La observabilidad DEBE funcionar con la biblioteca estándar de logging; NO DEBE requerir
  servicios externos.
- Los eventos DEBEN cumplir las exclusiones del Principio VII.

**Verificación**: tests que capturan logs y comprueban presencia de los campos y ausencia de
contenido sensible.

**Justificación**: los reintentos y la concurrencia solo son auditables si cada intento deja
rastro correlacionable.

### IX. Testing y calidad automatizada

- Las pruebas DEBEN usar pytest con soporte asíncrono.
- TDD DEBE aplicarse, con el ciclo RED → GREEN → REFACTOR, a reglas de negocio (validación de
  entrada, esquema, deduplicación, política de criticidad) y a mecanismos críticos de
  resiliencia (clasificación de errores, presupuesto de intentos, truncamiento, cancelación).
- La evidencia de la fase RED DEBE ser reproducible y PUEDE registrarse mediante resultados de
  ejecución, informes de desarrollo o registros de validación. Los commits DEBEN realizarse
  después de completar satisfactoriamente el ciclo aplicable; NO se exigen commits que
  contengan pruebas fallidas.
- La indicación genérica de pruebas opcionales de `tasks-template.md` queda subordinada a este
  principio (D20): `/speckit-tasks` DEBE generar tareas de prueba y TDD donde corresponda y
  `/speckit-analyze` DEBE verificarlo.
- La suite por defecto DEBE ser determinista, sin red, sin claves y sin consumo de APIs,
  usando respuestas simuladas para los fallos controlados.
- Las pruebas reales DEBEN estar separadas por proveedor, excluidas de la suite por defecto,
  y su resultado DEBE registrarse con fecha, modelo y estado PASS, FAIL o NOT_RUN.
- La cobertura DEBE ser al menos 90 % del código del producto, excluyendo la infraestructura
  generada por Spec Kit (`.specify/`, `.claude/`).
- Ruff y mypy DEBEN terminar sin errores.
- DEBE existir el workflow `.github/workflows/pre-entrega-02-ci.yml`, independiente del de
  `pre-entrega-01`, que ejecute tests, cobertura, Ruff y mypy sin secretos.
- La instalación limpia DEBE validarse siguiendo el README (CA-13).

**Verificación**: ejecución local y en CI de la suite, cobertura, Ruff y mypy; evidencia RED
reproducible para los ámbitos TDD; registro de pruebas reales con estados explícitos.

**Justificación**: la evaluación debe poder repetirse sin costo y con resultados estables.

### X. Reproducibilidad y experiencia del evaluador

- Las dependencias DEBEN ser reproducibles mediante versiones fijadas o archivo de bloqueo.
- El README DEBE ser autosuficiente: instalación, configuración y selección de proveedor,
  ejecución, pruebas sin consumo, pruebas reales con costo, errores posibles y ejemplo de
  salida JSON.
- DEBEN existir `.env.example`, un mini-script asíncrono de demostración y un ejemplo JSON.
- El producto DEBE instalarse y ejecutarse desde un clon limpio con una sola clave, sin
  Claude Code, ChatGPT ni Spec Kit.

**Verificación**: CA-13 ejecutado desde un clon limpio y registrado; revisión del README
contra PRD §8.

**Justificación**: el entregable académico es el repositorio; el evaluador debe reproducirlo
sin conocimiento previo.

## Alcance y restricciones técnicas

- **Precedencia**: el PRD v1.0 define qué construir; esta Constitution define cómo. Ante un
  conflicto entre ambos, el trabajo DEBE detenerse y escalarse al responsable; NO DEBE
  resolverse en silencio.
- **Stack fijado**: Python 3.12, Pydantic v2, LangChain (LCEL), ChatOpenAI y ChatAnthropic,
  pytest, Ruff, mypy, GitHub Actions.
- **Fuera de alcance** (PRD §8): API web, interfaz gráfica, persistencia, agentes, RAG,
  cambio automático de proveedor y streaming de objetos parciales.
- **Decisiones técnicas pendientes de la prueba de concepto**: esta Constitution NO las fija y
  NO DEBEN tratarse como restricciones hasta que el diseño técnico las resuelva:
  versiones de LangChain y SDKs, modelos por proveedor, valor del timeout, límite de salida y
  margen ante truncamiento, mecanismo interno de clasificación de dominio, forma de observar
  causas de finalización y metadatos por proveedor, plugin de pruebas asíncronas y
  herramienta de bloqueo de dependencias.
- **Aislamiento del repositorio**: los cambios de esta entrega DEBEN permanecer en
  `pre-entrega-02/`. Única excepción permanente y expresamente autorizada:
  `.github/workflows/pre-entrega-02-ci.yml`, con el propósito exclusivo de la integración
  continua de esta entrega; la autorización cubre su creación y mantenimiento.
  `pre-entrega-01/` y su workflow NO DEBEN modificarse. Cualquier otro archivo fuera de
  `pre-entrega-02/` DEBE autorizarse explícitamente antes de crearse.

## Flujo de desarrollo y quality gates

- **Secuencia SDD**: Constitution → `/speckit-specify` → `/speckit-clarify` (si hay
  ambigüedades) → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` →
  `/speckit-implement`. La feature `002-validated-pipeline` DEBE crearse en
  `specs/002-validated-pipeline/` y la rama Git DEBE seguir siendo `pre-entrega/02`.
- **Orden de implementación**: P0 (RF-001 a RF-008) DEBE completarse y verificarse antes de
  P1 (RF-009 a RF-011).
- **Prueba de concepto**: DEBE ejecutarse con ambos proveedores antes de cerrar el diseño de
  resiliencia, y sus resultados DEBEN registrarse en `research.md` de la feature.

### Constitution Check progresivo

Cada gate se evalúa según la etapa del ciclo:

- **Diseño** (`plan.md`, antes de la investigación y después del diseño): el plan DEBE
  describir cómo cumplirá cada principio. Se evalúa solo lo que existe en esa etapa.
- **Implementación** (cada incremento): DEBEN verificarse el código y las pruebas del
  incremento aplicable.
- **Entrega** (cierre de la pre-entrega): DEBE existir evidencia real de cada control
  obligatorio.

Estados admitidos:

| Estado | Significado |
|---|---|
| PASS | Cumplimiento comprobado |
| FAIL | Incumplimiento comprobado |
| PLANNED | Cumplimiento previsto, pendiente de ejecución |
| NOT_APPLICABLE | Control no aplicable, con justificación |
| NOT_RUN | Control pendiente de ejecución |

PLANNED es válido durante el diseño. En la entrega, PLANNED y NOT_RUN NO constituyen
evidencia de cumplimiento de un control obligatorio. Un FAIL o un NOT_APPLICABLE sin
justificación DEBE resolverse o registrarse como excepción aprobada en "Complexity Tracking".

| Gate | Principio | Diseño | Implementación | Entrega |
|---|---|---|---|---|
| G1 | I | Spec y plan citan RF/CA/Dxx; nada fuera de alcance | Tareas y tests del incremento citan su origen | Matriz completa: 11 RF y 13 CA con evidencia |
| G2 | II | Módulos, dependencias y necesidad de cada abstracción definidos | Sin imports de pre-entrega-01; estructura según plan | Revisión final de estructura |
| G3 | III | Contrato y composición LCEL diseñados según PRD | Tests de entrada y esquema; cadena con prompt, pipe y salida estructurada | CA-01 a CA-06 y CA-11 con evidencia |
| G4 | IV | Estrategia async, timeout, cancelación y lotes definida | Camino async; tests de cancelación y de CA-12 deterministas | CA-10 y CA-12 en PASS |
| G5 | V | Selección por configuración y frontera de proveedores definida | Tests de una sola clave y de traducción de errores | CA-11 registrado por proveedor |
| G6 | VI | Tabla de clasificación y presupuesto de tres intentos definidos | Tests por categoría; SDK sin reintentos ocultos | CA-07 a CA-10 en PASS |
| G7 | VII | Separación de roles y política de sanitización definidas | Tests con valores centinela e instrucción incrustada | CA-05 y CA-09 en PASS |
| G8 | VIII | Eventos y campos de RF-008 definidos | Tests de presencia de campos y ausencia de contenido sensible | Logs verificados en la demo |
| G9 | IX | Estrategia de pruebas, TDD y CI definida | Evidencia RED/GREEN; suite sin red en verde | Cobertura ≥ 90 %, Ruff, mypy y CI en PASS |
| G10 | X | Herramienta de dependencias y contenido del README definidos | `.env.example`, mini-script y ejemplo JSON presentes | CA-13 desde clon limpio en PASS |

### Revisión antes de commit

- Todo commit DEBE superar `git diff --cached --check` y verificaciones de alcance (sin
  archivos ajenos a `pre-entrega-02/` salvo la excepción autorizada), seguridad (sin secretos
  ni configuraciones privadas) e integridad (sin cambios en `pre-entrega-01/`).
- Los commits de código DEBEN además tener la suite por defecto en verde.
- Los commits exclusivamente documentales previos a la implementación PUEDEN realizarse sin
  una suite funcional todavía inexistente, siempre que superen sus validaciones documentales,
  de integridad, alcance y seguridad.

## Governance

- Esta Constitution prevalece sobre otras prácticas del proyecto. Las revisiones de código y
  los artefactos SDD DEBEN verificar su cumplimiento.
- **Versionado semántico**: MAJOR para eliminaciones o redefiniciones incompatibles de
  principios o gobernanza; MINOR para incorporación o ampliación material de principios o
  secciones; PATCH para aclaraciones, redacción y correcciones sin efecto normativo.
- **Enmiendas**: toda modificación DEBE incluir justificación, incremento de versión, informe
  de impacto sobre plantillas y artefactos dependientes, y aprobación del responsable del
  proyecto.
- **Excepciones**: DEBEN ser explícitas, acotadas, registradas en "Complexity Tracking" del
  plan correspondiente o en esta Constitution, y aprobadas por el responsable. No existen
  excepciones implícitas.
- **Cumplimiento**: `/speckit-plan` DEBE incluir el Constitution Check; `/speckit-analyze`
  DEBE ejecutarse antes de implementar; toda violación de un DEBE se trata como CRITICAL.
- **Relación con el PRD**: la implementación DEBE respetar los requisitos del PRD ratificado.
  Las decisiones técnicas pendientes de la prueba de concepto NO DEBEN convertirse en
  restricciones constitucionales sin una enmienda.
- **Plantillas de Spec Kit**: las plantillas originales se preservan sin modificar (D20).
  Ante una diferencia entre una plantilla genérica y esta Constitution, prevalece esta
  Constitution.
- **Ratificación**: la versión 1.0.0 fue ratificada por el responsable del proyecto,
  Maximiliano Andrés Adad, el 2026-12-24 (D18). Toda enmienda posterior DEBE registrar su
  fecha solo después de la aprobación efectiva del responsable.

**Version**: 1.0.0 | **Ratified**: 2026-12-24 | **Last Amended**: 2026-12-24
