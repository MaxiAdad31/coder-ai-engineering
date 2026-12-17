# Feature Specification: Unified Async LLM Client

**Feature Branch**: `pre-entrega/01`  
**Feature ID**: `001-unified-async-llm-client`  
**Created**: 2026-12-14  
**Status**: Approved  
**Input**: Pre-entrega 01, program-summary.pdf, pp. 10–14; Constitution v1.0.0; Clarify CL-01–CL-20.
**Revision**: 2

## Propósito y alcance

Permitir que desarrolladores consuman modelos de OpenAI y Anthropic mediante una interfaz común asíncrona, con entradas validadas, respuestas normalizadas y fallos controlados, sin modificar la lógica consumidora al cambiar de proveedor. Incluye texto, historial aportado por el consumidor, generación completa, streaming, configuración, resiliencia y demostración reproducible. Excluye memoria interna, fallback automático, RAG, agentes, herramientas, multimodalidad, persistencia, API REST y GUI.

## User Scenarios & Testing

Los escenarios usan Given–When–Then. Las pruebas independientes emplearán proveedores simulados salvo las cuatro verificaciones reales manuales de US-06. P2 indica orden de desarrollo, no opcionalidad.

### User Story 1 — Seleccionar proveedor (Priority: P1)
Como desarrollador quiero elegir el proveedor por configuración para conservar mi lógica consumidora.

**Why this priority**: Es la capacidad central de abstracción (35% de la rúbrica junto con US-02).

**Independent Test**: Ejecutar la misma operación consumidora con dos instancias configuradas para proveedores diferentes.

**Acceptance Scenarios**:
- AC-001 (FR-001, FR-002): Given configuraciones válidas de ambos proveedores, When se crean dos clientes y se invoca la misma operación, Then cada uno usa exclusivamente su proveedor y el contrato común permanece idéntico.
- AC-002 (FR-003): Given un proveedor desconocido, When se intenta crear el cliente, Then se rechaza la configuración sin llamadas externas.

### User Story 2 — Generar respuesta completa (Priority: P1)
Como desarrollador quiero enviar mensajes y recibir una respuesta normalizada sin interpretar formatos propietarios.

**Why this priority**: Establece el contrato básico de consumo.

**Independent Test**: Simular una respuesta de cada proveedor y verificar texto y metadatos.

**Acceptance Scenarios**:
- AC-003 (FR-004, FR-005, FR-006): Given mensajes válidos con historial e instrucciones de sistema, When se solicita generación completa a cada proveedor, Then se preserva su significado y se obtiene texto, proveedor, modelo, motivo de finalización y consumo cuando estén disponibles.
- AC-004 (FR-007): Given un modelo explícito válido, When se genera texto, Then se solicita ese modelo sin sustituirlo silenciosamente.
- AC-005 (FR-004, FR-006): Given dos solicitudes independientes y metadatos ausentes en una respuesta, When se ejecutan, Then no se incorpora historial de la primera en la segunda y los metadatos ausentes se representan como no disponibles, no como cero inventado.
- AC-006 (FR-005, NFR-002): Given una operación externa simulada suspendida, When otra tarea asíncrona está lista, Then esta progresa antes de finalizar la generación.

### User Story 3 — Consumir streaming (Priority: P1)
Como desarrollador quiero recibir texto incrementalmente para procesarlo antes de la finalización.

**Why this priority**: Streaming representa el 25% de la rúbrica.

**Independent Test**: Proveedor simulado con tres fragmentos y una barrera controlada entre emisiones.

**Acceptance Scenarios**:
- AC-007 (FR-008, FR-009): Given tres fragmentos separados por barreras, When se consume el generador asíncrono, Then el primero llega antes de liberar la siguiente barrera y los tres se entregan en orden, sin duplicaciones ni alteración del texto.
- AC-008 (FR-010, NFR-006): Given un stream activo, When el consumidor cancela la tarea, Then se propaga la cancelación, se libera el recurso y no se emite más texto ni se reintenta.
- AC-009 (FR-008, NFR-002): Given un stream esperando datos, When otra tarea está lista, Then esta progresa sin esperar el fin del stream.

- AC-024 (FR-010, NFR-006): Given un stream activo, When el consumidor cierra explícitamente el generador, Then el cierre finaliza normalmente, libera recursos y no emite más texto ni reintenta.

### User Story 4 — Validar entradas y configuración (Priority: P1)
Como responsable de configuración quiero detectar errores antes de consumir recursos externos.

**Why this priority**: Pydantic representa el 20% de la rúbrica.

**Independent Test**: Parametrizar entradas válidas e inválidas y contar invocaciones externas.

**Acceptance Scenarios**:
- AC-010 (FR-011): Given lista vacía, rol inválido, contenido vacío o tipo incorrecto, When se valida la solicitud, Then se rechaza sin llamadas externas.
- AC-011 (FR-012, FR-013): Given temperatura fuera de [0,2] o no finita, o max_tokens no entero positivo, booleano o fraccionario, When se valida la configuración, Then se rechaza; los límites válidos se aceptan en el esquema general.
- AC-012 (FR-014): Given una incompatibilidad conocida del modelo o proveedor, When se valida la solicitud, Then se rechaza sin ajustar parámetros ni llamar al proveedor.
- AC-013 (FR-015): Given credencial ausente o vacía del proveedor elegido, When se crea el cliente, Then se informa el fallo sin llamada externa ni exposición del secreto.

- AC-025 (FR-007): Given un modelo vacío o compuesto solo por espacios, When se valida la configuración, Then se rechaza antes de cualquier llamada externa.
- AC-026 (FR-016, FR-019): Given timeout cero, negativo, no finito, booleano o no numérico, o reintentos negativos, fraccionarios o booleanos, When se valida la configuración, Then se rechaza sin llamadas externas; timeout positivo finito y reintentos enteros no negativos son válidos.
- AC-027 (FR-004, FR-014): Given instrucciones system al inicio o en una posición conocida incompatible, When se valida la solicitud, Then se aceptan las iniciales compatibles y se rechazan las incompatibles sin llamadas externas ni reordenamiento silencioso.

### User Story 5 — Gestionar errores externos (Priority: P1)
Como desarrollador quiero distinguir fallos recuperables de permanentes y recibir errores normalizados.

**Why this priority**: Resiliencia representa el 20% de la rúbrica.

**Independent Test**: Simular fallos de transporte, tasa, cuota y autenticación sin consumir APIs reales.

**Acceptance Scenarios**:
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

### User Story 6 — Ejecutar y verificar la solución (Priority: P2)
Como evaluador quiero reproducir la demostración para verificar ambos proveedores y modos.

**Why this priority**: Es obligatoria para la entrega y depende de las capacidades anteriores.

**Independent Test**: Seguir el README desde un entorno limpio con Python 3.12 y credenciales autorizadas.

**Acceptance Scenarios**:
- AC-021 (FR-023, NFR-001, NFR-011): Given un entorno limpio y .env.example, When se sigue el README y se configura únicamente el proveedor elegido, Then se puede iniciar la demostración sin editar código ni versionar credenciales.
- AC-022 (FR-024): Given credenciales y modelos válidos de OpenAI y Anthropic, When se ejecuta main.py con cada proveedor, Then se demuestra «¿Qué es la entropía?» en modo completo y streaming: cuatro combinaciones verificadas manualmente, con evidencia sin secretos.
- AC-023 (FR-020, FR-022, FR-024): Given un fallo esperado de proveedor, When se ejecuta la demostración, Then se presenta un diagnóstico controlado, sin traceback de error esperado ni secretos, y se gestiona el cierre de recursos.

- AC-031 (NFR-004): Given los entregables candidatos, When se revisa schemas.py, Then contiene ChatMessage con role y content, ModelResponse y validación Pydantic de configuración.

### Edge Cases

| ID | Caso | Resultado | Escenario |
|---|---|---|---|
| EC-01 | Proveedor desconocido | Rechazo local | AC-002 |
| EC-02 | Modelo vacío o espacios | Rechazo local | AC-025 |
| EC-03 | Lista de mensajes vacía | Rechazo local | AC-010 |
| EC-04 | Contenido vacío o espacios | Rechazo local | AC-010 |
| EC-05 | Rol no soportado | Rechazo local | AC-010 |
| EC-06 | Temperatura inválida o no finita | Rechazo local | AC-011 |
| EC-07 | max_tokens cero, negativo, fraccionario o booleano | Rechazo local | AC-011 |
| EC-08 | Credencial ausente | Rechazo local | AC-013 |
| EC-09 | Credencial inválida | Error sin retry | AC-016 |
| EC-10 | Rate limit transitorio | Retry acotado | AC-015 |
| EC-11 | Cuota agotada | Error sin retry | AC-016 |
| EC-12 | Timeout | Retry acotado si recuperable | AC-014 |
| EC-13 | Fallo antes del primer fragmento | Retry si recuperable | AC-017 |
| EC-14 | Fallo tras primer fragmento | Error sin reinicio | AC-018 |
| EC-15 | Cancelación o cierre explícito | Propagación de cancelación o cierre normal; liberación de recursos | AC-008, AC-024 |
| EC-16 | Metadatos ausentes | No disponibles | AC-005 |
| EC-17 | Respuesta sin texto utilizable | Error controlado | AC-020 |
| EC-18 | Reintentos agotados o deshabilitados | Error controlado | AC-015 |
| EC-19 | Instrucción system incompatible con posición admitida | Rechazo local | AC-027 |
| EC-20 | Rate limiting ambiguo | Error sin retry | AC-028 |
| EC-21 | Espera indicada fuera de límites | Error sin retry prematuro | AC-029 |
| EC-22 | Timeout o reintentos inválidos | Rechazo local | AC-026 |
| EC-23 | Reintentos internos del SDK | Presupuesto global respetado | AC-030 |

## Requirements

### Functional Requirements

- **FR-001**: El sistema DEBE seleccionar OpenAI o Anthropic al crear el cliente mediante configuración.
- **FR-002**: DEBE exponer un contrato común de generación completa y streaming; la selección no requiere modificar la lógica consumidora.
- **FR-003**: DEBE rechazar proveedores no soportados antes de realizar llamadas externas.
- **FR-004**: DEBE aceptar mensajes textuales con roles system, user y assistant, preservando su significado y orden. Las instrucciones system se admiten al inicio; las posiciones conocidas incompatibles se rechazan sin reordenamiento silencioso. El historial pertenece al consumidor; no se mantiene memoria entre solicitudes.
- **FR-005**: DEBE generar respuestas completas de forma asíncrona.
- **FR-006**: DEBE retornar ModelResponse con texto, proveedor y modelo, y motivo de finalización y consumo de tokens cuando estén disponibles. No inventará metadatos; una respuesta sin texto utilizable no se considerará éxito.
- **FR-007**: DEBE exigir un modelo explícito no vacío ni compuesto solo por espacios y no sustituirlo silenciosamente.
- **FR-008**: DEBE exponer streaming mediante un generador asíncrono (yield y consumo con async for) de fragmentos de texto, sin esperar la respuesta completa.
- **FR-009**: DEBE conservar el orden y contenido de los fragmentos; no emitir eventos sin texto como fragmentos.
- **FR-010**: DEBE propagar la cancelación de tareas y permitir el cierre explícito normal del stream; en ambos casos liberará recursos sin reintentos.
- **FR-011**: DEBE validar mensajes antes de llamadas externas; lista no vacía, roles permitidos y contenido textual no vacío ni compuesto solo por espacios.
- **FR-012**: DEBE validar temperatura numérica finita entre 0 y 2 inclusive en el esquema general.
- **FR-013**: DEBE validar max_tokens como entero positivo, excluyendo booleanos y fracciones.
- **FR-014**: DEBE rechazar incompatibilidades conocidas del proveedor/modelo antes de la llamada, sin recortar ni alterar parámetros. Las incompatibilidades no detectables localmente se informarán como errores controlados.
- **FR-015**: DEBE detectar ausencia de credenciales del proveedor elegido sin exigir las del otro.
- **FR-016**: DEBE controlar fallos de conexión y timeout; el timeout será numérico, positivo, finito y configurable, excluyendo booleanos.
- **FR-017**: DEBE distinguir rate limiting transitorio de cuota agotada cuando la información del proveedor lo permita; ante tasa ambigua sin evidencia suficiente de transitoriedad no reintentará.
- **FR-018**: DEBE controlar autenticación inválida, cuota agotada y solicitudes permanentemente inválidas sin reintentos.
- **FR-019**: DEBE permitir un número finito configurable de reintentos adicionales, entero no negativo, excluyendo booleanos, por defecto 2; aplicar espera progresiva no bloqueante únicamente a fallos transitorios. El presupuesto total incluye reintentos internos del SDK; no se multiplicará entre capas. DEBE respetar las indicaciones válidas de espera del proveedor dentro de los límites operativos configurados; si no puede respetarlas, informará el fallo sin reintentar prematuramente.
- **FR-020**: DEBE comunicar fallos esperados mediante excepciones de dominio normalizadas, con categoría y diagnóstico seguro, sin exponer secretos. La cancelación no se convertirá en fallo recuperable. Una generación completa o un stream finalizado sin texto utilizable DEBE informar una excepción de dominio, sin presentar éxito vacío.
- **FR-021**: DEBE permitir recuperación automática del stream solo antes de entregar texto y dentro del presupuesto de FR-019; después del primer fragmento, informará el fallo sin reiniciar ni cambiar proveedor.
- **FR-022**: DEBE permitir que el consumidor capture fallos esperados y continúe su flujo; no garantiza éxito de solicitudes posteriores si persiste el fallo externo.
- **FR-023**: DEBE permitir configurar proveedor, modelo, parámetros y credenciales mediante variables de entorno; la demostración cargará .env y se entregará .env.example sin secretos.
- **FR-024**: DEBE incluir main.py que formule «¿Qué es la entropía?» en modo completo y streaming para el proveedor configurado, capture fallos esperados y cierre recursos.

### Non-functional Requirements and Constraints

- **NFR-001**: Python 3.12 y entorno virtual reproducible.
- **NFR-002**: I/O y esperas de reintento no bloqueantes mediante asincronía.
- **NFR-003**: SDK oficiales AsyncOpenAI y AsyncAnthropic; AsyncLLMManager, BaseLLMClient abstracto, OpenAIClient y AnthropicClient según la guía académica. Las firmas y diseño interno se resolverán en etapa 05.
- **NFR-004**: El entregable schemas.py DEBE contener los esquemas Pydantic ChatMessage (role, content), ModelResponse y validación de configuración; secretos protegidos con SecretStr; tipado explícito.
- **NFR-005**: Cero credenciales reales en código, repositorio, logs, excepciones o evidencias.
- **NFR-006**: Liberación de recursos en éxito, fallo, cancelación y cierre explícito.
- **NFR-007**: Dependencias mínimas explícitas: openai, anthropic, pydantic y python-dotenv como base académica; herramientas de desarrollo justificadas.
- **NFR-008**: TDD obligatorio para comportamiento funcional y cobertura de líneas productivas ≥85%.
- **NFR-009**: Pruebas automatizadas deterministas sin APIs reales; pruebas reales manuales para ambos proveedores y modos.
- **NFR-010**: Ruff sin errores y GitHub Actions exitoso antes de entrega.
- **NFR-011**: README en español con instalación, configuración, ejecución y verificación; código en inglés.
- **NFR-012**: Trazabilidad de requisitos a escenarios y posteriormente pruebas; aprobación humana y cambios versionados en Git conforme a Constitution v1.0.0.

### Key Entities

- Model Configuration: proveedor, modelo, temperatura, máximo de tokens, timeout, presupuesto de reintentos y referencia segura a credenciales.
- Chat Message: rol y contenido textual ordenado.
- Generation Request: mensajes y configuración aplicable a una operación; entidad conceptual, no obliga a una clase adicional.
- Model Response: texto, proveedor, modelo y metadatos opcionales de finalización y consumo.
- LLM Error: categoría, diagnóstico seguro y condición de recuperación.
- Stream Fragment: fragmento textual incremental; no requiere objeto estructurado.

## Success Criteria

### Measurable Outcomes

- **SC-001**: 2/2 proveedores intercambiables mediante el mismo contrato consumidor (AC-001–006).
- **SC-002**: 4/4 combinaciones proveedor/modo verificadas manualmente con APIs reales (AC-022).
- **SC-003**: 100% de escenarios de streaming AC-007–009, AC-017–018 y AC-024 aprobados.
- **SC-004**: 100% de entradas inválidas definidas rechazadas localmente, con cero llamadas externas (AC-002, AC-010–013 y AC-025–027).
- **SC-005**: 100% de escenarios de resiliencia AC-014–020, AC-023 y AC-028–030 aprobados; presupuesto respetado y cero reinicios tras emisión parcial.
- **SC-006**: 100% de FR y NFR vinculados a evidencia de aceptación antes de entrega.
- **SC-007**: Cero secretos reales expuestos en artefactos y evidencias revisados.
- **SC-008**: Cobertura de líneas productivas ≥85%.
- **SC-009**: 100% de pruebas automatizadas exitosas.
- **SC-010**: Cero errores de Ruff.
- **SC-011**: Una instalación limpia reproducible siguiendo README (AC-021).
- **SC-012**: Pipeline CI exitoso en el commit candidato a entrega.

Estos objetivos son futuros criterios de aceptación, no resultados obtenidos durante Specify.

## Clarifications

### Session 2026-12-14

- CL-01: Proveedor seleccionado al crear el cliente por configuración (FR-001).
- CL-02: Modelo explícito por configuración (FR-007).
- CL-03: Roles system, user y assistant (FR-004, FR-011).
- CL-04: Texto, proveedor, modelo, motivo de finalización y consumo cuando disponible (FR-006).
- CL-05: Historial administrado por el consumidor (FR-004).
- CL-06: Fragmentos de texto ordenados (FR-008–009).
- CL-07: Rechazo local de incompatibilidades conocidas (FR-014).
- CL-08: Excepciones de dominio y captura controlada en demostración (FR-020, FR-024).
- CL-09: Sin reinicio tras entregar texto parcial; el consumidor conserva lo recibido (FR-021).
- CL-10: Dos reintentos adicionales por defecto, configurables, con espera progresiva (FR-019).

- CL-11: Instrucciones system al inicio; rechazo de posiciones conocidas incompatibles (FR-004, FR-014; AC-027).
- CL-12: Excepción de dominio ante respuesta sin texto utilizable (FR-006, FR-020; AC-020).
- CL-13: Rechazo de mensajes vacíos, temperaturas no finitas y max_tokens booleano o fraccionario (FR-011, FR-012, FR-013; AC-010, AC-011).
- CL-14: Sin retry automático ante tasa ambigua sin evidencia suficiente de transitoriedad (FR-017, FR-019; AC-028).
- CL-15: Presupuesto global incluye reintentos internos del SDK (FR-019; AC-030).
- CL-16: Propagación de cancelación y cierre explícito normal; liberación de recursos sin retry (FR-010, NFR-006; AC-008, AC-024).
- CL-17: Rechazo local de modelo vacío o espacios (FR-007; AC-025).
- CL-18: Respetar espera válida indicada dentro de límites configurados; de otro modo informar fallo sin retry prematuro (FR-019, FR-020; AC-029).
- CL-19: Timeout numérico positivo finito y reintentos enteros no negativos, excluyendo booleanos (FR-016, FR-019; AC-026).
- CL-20: schemas.py obligatorio (NFR-004; AC-031).

## Assumptions

- El consumidor aporta credenciales autorizadas, conectividad, cuota y modelos compatibles con generación textual; las pruebas reales pueden generar costos.
- El rango general de temperatura no implica soporte universal: se respetarán restricciones conocidas del proveedor/modelo (por ejemplo, rango más estrecho o parámetro no admitido). La matriz exacta se verificará en Plan & Design.
- No se promete equivalencia semántica exacta entre respuestas de modelos distintos ni latencia fija. Los fragmentos no necesariamente equivalen a tokens individuales.
- La fórmula de espera, valores de timeout, firmas, representación de metadatos ausentes y versiones de dependencias se definirán en etapa 05, sin modificar las obligaciones funcionales.
- No hay garantía de ejecución exactamente una vez ni de ausencia de costos duplicados por reintentos de red.

## Traceability

### Requisitos de origen académico

| ID | Origen | Requisitos | Evidencia prevista |
|---|---|---|---|
| CR-01 | Intercambiabilidad | FR-001–002 | AC-001 |
| CR-02 | Selección dinámica | FR-001,003,007; NFR-003 | AC-001,002,004,025 |
| CR-03 | Asincronía | FR-005,008; NFR-002 | AC-006,009 |
| CR-04 | SDK oficiales | NFR-003 | Revisión de código y AC-022 |
| CR-05 | Generación completa | FR-005–006 | AC-003 |
| CR-06 | Streaming | FR-008–010 | AC-007–009,024 |
| CR-07 | Mensajes Pydantic | FR-004,011; NFR-004 | AC-010,027,031 y revisión de esquemas |
| CR-08 | ModelResponse | FR-006; NFR-004 | AC-003,005,020,031 |
| CR-09 | Configuración validada | FR-012–015,016,019; NFR-004 | AC-011–013,025–027,031 |
| CR-10 | Red y rate limit | FR-016–017,019–022 | AC-014,015,017–019,026,028–030 |
| CR-11 | Autenticación y cuota | FR-018,020 | AC-016 |
| CR-12 | Python 3.12 | NFR-001 | AC-021 y CI |
| CR-13 | Entorno y ejemplo | FR-023; NFR-005,007 | AC-021 y revisión de secretos |
| CR-14 | Demostración | FR-024 | AC-022,023 |
| CR-15 | README | NFR-011 | AC-021 |

### Rúbrica

| Criterio | Peso | Cobertura funcional |
|---|---:|---|
| Abstracción y gestión | 35% | US-01/02, FR-001–007, NFR-003 |
| Streaming asíncrono | 25% | US-03, FR-008–010,021, NFR-002 |
| Pydantic | 20% | US-04, FR-011–015, NFR-004 |
| Resiliencia | 20% | US-05, FR-016–022 |

### Constitution v1.0.0

| Principio | Requisitos | Evidencia prevista |
|---|---|---|
| I. Specification First | NFR-012 | Spec aprobada antes de diseño/implementación |
| II. Test First & Traceability | NFR-008,009,012 | TDD, matriz de pruebas, SC-006,008,009 |
| III. Modularity & Simplicity | FR-001–002,004; NFR-003,007 | AC-001,005 y revisión de dependencias |
| IV. Async & Type Safety | FR-005,008,011–014; NFR-001–004 | AC-006,007,009–012,024–027,031 y revisión de código |
| V. Security & Resilience | FR-015–022; NFR-005–006 | AC-008,013–020,023–024,026,028–030 y SC-007 |
| VI. Quality & Reproducibility | FR-023–024; NFR-008–012 | AC-021–023 y SC-008–012 |

### Trazabilidad de Clarify y observaciones

| Decisión | Requisitos | Evidencia prevista |
|---|---|---|
| CL-01 | FR-001 | AC-001 |
| CL-02 | FR-007 | AC-004, AC-025 |
| CL-03 | FR-004, FR-011 | AC-003, AC-010 |
| CL-04 | FR-006 | AC-003, AC-005 |
| CL-05 | FR-004 | AC-005 |
| CL-06 | FR-008, FR-009 | AC-007 |
| CL-07 | FR-014 | AC-012, AC-027 |
| CL-08 | FR-020, FR-024 | AC-016, AC-023 |
| CL-09 | FR-021 | AC-018 |
| CL-10 | FR-019 | AC-014, AC-015 |
| CL-11 | FR-004, FR-014 | AC-027 |
| CL-12 | FR-006, FR-020 | AC-020 |
| CL-13 | FR-011, FR-012, FR-013 | AC-010, AC-011 |
| CL-14 | FR-017, FR-019 | AC-028 |
| CL-15 | FR-019 | AC-030 |
| CL-16 | FR-010, NFR-006 | AC-008, AC-024 |
| CL-17 | FR-007 | AC-025 |
| CL-18 | FR-019, FR-020 | AC-029 |
| CL-19 | FR-016, FR-019 | AC-026 |
| CL-20 | NFR-004 | AC-031 |

| Observación | Decisión | Evidencia documental prevista |
|---|---|---|
| OBS-01 | CL-16 | AC-008, AC-024 |
| OBS-02 | CL-17 | AC-025 |
| OBS-03 | CL-18 | AC-029 |
| OBS-04 | CL-19 | AC-026 |
| OBS-05 | CL-20 | AC-031 |
| OBS-06 | CL-11 a CL-20 | Clarifications y matriz precedente |

### Evidencia complementaria de restricciones

| Requisito | Evidencia prevista |
|---|---|
| NFR-001 | AC-021, CI Python 3.12 |
| NFR-002 | AC-006, AC-009, AC-014 |
| NFR-003 | AC-001, AC-022 y revisión de contrato abstracto y SDK |
| NFR-004 | AC-031, revisión de tipado y protección de secretos |
| NFR-005 | SC-007, revisión de código, logs y evidencias |
| NFR-006 | AC-008, AC-024, AC-023 y revisión de cierre en éxito y fallo |
| NFR-007 | Revisión de dependencias declaradas y aprobaciones |
| NFR-008 | Evidencia Red-Green-Refactor y SC-008 |
| NFR-009 | SC-002, SC-009 y revisión de aislamiento de pruebas |
| NFR-010 | SC-010, SC-012 |
| NFR-011 | AC-021 y revisión de idioma |
| NFR-012 | SC-006, aprobación humana y revisión Git/PR |


## Approval

- Estado: APPROVED.
- Specification revision: 2.
- Responsable: Maximiliano Andrés Adad.
- Fecha de aprobación: 2026-12-15.
- Constitution: v1.0.0.
- Decisiones Clarify ratificadas: 20/20.
- Observaciones resueltas y revisadas: 6/6.
- Validación estructural local previa: 37/37.
- Preservación de identificadores: 7/7.
- Checklist de calidad previo: 35/35.
- Revisión semántica, académica y constitucional: confirmada.
- Baseline funcional: aprobada por el responsable.
- Versionado de baseline: autorizado.
- Etapa 05: pendiente de autorización explícita.
