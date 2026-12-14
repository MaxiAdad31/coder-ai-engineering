<!--
Sync Impact Report
Version change: initial template -> 1.0.0
Added principles: I. Specification First; II. Test First & Traceability;
III. Modularity & Simplicity; IV. Async & Type Safety;
V. Security & Resilience; VI. Quality & Reproducibility.
Added sections: Technical Constraints; Development Workflow and Quality Gates;
Governance.
Removed principles: none (initial ratification).
Templates requiring review:
- PENDING: spec-template.md (acceptance criteria and traceability).
- PENDING: plan-template.md (Constitution Check).
- PENDING: tasks-template.md (mandatory functional TDD).
- PENDING: checklist-template.md (requirements quality).
- PENDING: generic integration commands (consistency with constitution).
Follow-up: record actual local template review and changes before commit.
-->
# Unified Async LLM Client Constitution

## Core Principles

### I. Specification First (NON-NEGOTIABLE)

- Toda funcionalidad MUST contar con requisitos y criterios de aceptación aprobados antes de su implementación.
- Los requisitos obligatorios del curso MUST mantenerse trazables a especificaciones, tareas y evidencias de aceptación.
- Las ambigüedades que afecten comportamiento, contratos o seguridad MUST resolverse antes de implementar.
- Los cambios de alcance MUST actualizar los artefactos SDD afectados y recibir aprobación humana.

**Justificación:** controlar el alcance y reducir retrabajo mediante requisitos verificables.

### II. Test First & Traceability (NON-NEGOTIABLE)

- Todo comportamiento funcional nuevo o modificado MUST seguir Red-Green-Refactor: prueba que falla por el motivo esperado, implementación mínima y refactorización con pruebas exitosas.
- Cada requisito funcional MUST vincularse con pruebas o evidencias de aceptación identificables.
- Las pruebas automatizadas MUST cubrir éxito, límites de validación, errores, selección de proveedor y streaming, sin llamadas externas ni credenciales reales.
- Las dependencias externas MUST poder sustituirse por mocks o fakes.

**Justificación:** prevenir regresiones y demostrar el cumplimiento funcional sin depender de servicios externos.

### III. Modularity & Simplicity

- Los proveedores MUST implementar un contrato común y seleccionarse mediante configuración.
- Las particularidades de cada SDK MUST quedar encapsuladas; cambiar de proveedor no debe exigir cambios en la lógica consumidora dentro del contrato común.
- Las abstracciones y dependencias MUST justificarse por necesidades concretas; se evitarán capas y funcionalidades innecesarias.

**Justificación:** reducir acoplamiento y facilitar pruebas y mantenimiento.

### IV. Async & Type Safety (NON-NEGOTIABLE)

- Toda comunicación con LLMs MUST ser asíncrona y no bloquear el event loop.
- Los proveedores MUST utilizar sus SDK oficiales asíncronos.
- El streaming MUST entregar fragmentos incrementalmente mediante generadores asíncronos.
- Las interfaces públicas MUST tener anotaciones de tipos; mensajes, configuración y respuestas normalizadas MUST utilizar Pydantic.
- Las entradas inválidas MUST rechazarse antes de llamar al proveedor; las restricciones específicas de cada proveedor MUST respetarse.
- Los recursos asíncronos MUST liberarse al finalizar, ante errores o cancelación.

**Justificación:** garantizar integridad de datos y ejecución asíncrona correcta.

### V. Security & Resilience (NON-NEGOTIABLE)

- Las credenciales MUST obtenerse mediante variables de entorno o mecanismos seguros y MUST NOT aparecer en código, Git, logs o errores. Los secretos en modelos Pydantic MUST utilizar SecretStr o protección equivalente.
- Los errores de red, timeout, autenticación, cuota y rate limiting MUST manejarse de forma controlada, sin terminar inesperadamente el flujo consumidor.
- Las llamadas externas MUST tener límites de tiempo; los reintentos MUST ser acotados, configurables y exclusivos de fallos transitorios, evitando duplicación entre capas.
- Los errores permanentes MUST NOT reintentarse automáticamente. Los límites de tasa recuperables deben respetar las indicaciones de espera del proveedor cuando existan.
- El streaming parcialmente entregado MUST NOT reiniciarse silenciosamente; la cancelación MUST propagarse correctamente.
- Los diagnósticos MUST ser útiles sin revelar secretos ni contenido sensible.

**Justificación:** evitar fugas, costos innecesarios y fallos no controlados.

### VI. Quality & Reproducibility

- El proyecto MUST poder instalarse y ejecutarse siguiendo el README, con dependencias declaradas y versiones reproducibles.
- Las pruebas automatizadas y Ruff MUST finalizar exitosamente; la cobertura de líneas del código productivo MUST alcanzar al menos 85%, sin reemplazar pruebas de escenarios críticos.
- GitHub Actions MUST ejecutar controles automatizados sin credenciales reales.
- Antes de entregar, MUST realizarse manualmente pruebas reales de OpenAI y Anthropic en modo normal y streaming, con autorización, consumo acotado y evidencia sin secretos.
- La documentación MUST mantenerse sincronizada con la implementación.

**Justificación:** permitir evaluación reproducible y verificar la integración real sin depender de ella en CI.

## Technical Constraints

- Python 3.12; SDK oficiales openai y anthropic (AsyncOpenAI y AsyncAnthropic); Pydantic; python-dotenv.
- Pytest, Ruff y GitHub Actions para calidad. Dependencias adicionales solo cuando sean necesarias, justificadas y aprobadas.
- GitHub Spec Kit 1.5.0, integración generic, ChatGPT y terminal; respetar ADR-0001 y activar SPECIFY_INIT_DIR para la pre-entrega.
- Mantener el proyecto dentro de pre-entrega-01, sin Git anidado; la infraestructura CI compartida reside en la raíz Git.
- Documentación en español; identificadores y código en inglés; commits en inglés con Conventional Commits.
- No ampliar el alcance a interfaces gráficas, servicios web, RAG, bases de datos o frameworks de agentes sin aprobación explícita.

### Mandatory Course Deliverables

- BaseLLMClient con contrato asíncrono; OpenAIClient y AnthropicClient; AsyncLLMManager con selección por configuración.
- schemas.py con ChatMessage (role, content), ModelResponse y validación Pydantic de configuración, incluyendo temperatura general de 0 a 2 y max_tokens; respetar límites específicos del proveedor.
- Generación completa y streaming mediante yield y async for.
- Manejo controlado de errores externos.
- .env.example sin secretos; main.py que demuestre ambos modos con «¿Qué es la entropía?»; README de instalación, configuración y ejecución.

## Development Workflow and Quality Gates

El flujo será Constitution → Specify → Clarify → Plan → Checklist → Tasks → Analyze → Implement → Validate. Los artefactos requeridos MUST revisarse y aprobarse antes de implementar.

### Constitution Check

Cada plan MUST evaluar los seis principios con evidencia prevista y estado PASS, FAIL o N/A justificado. Un incumplimiento MUST resolverse antes de implementar. Los principios NON-NEGOTIABLE y requisitos obligatorios del curso no admiten excepciones ordinarias.

### Quality Gates

Antes de cerrar una funcionalidad: criterios de aceptación satisfechos, pruebas exitosas, Ruff sin errores, cobertura mínima del 85% del código productivo, ausencia de secretos versionados y documentación actualizada.

Antes de integrar en main: CI exitoso, cuatro escenarios reales verificados manualmente (dos proveedores por dos modos), revisión de la rúbrica y aprobación humana registrada en el Pull Request. El responsable puede registrar su revisión explícita si trabaja solo; no se presupone una aprobación formal de GitHub por el autor de su propio PR.

### Human Oversight

Los asistentes pueden proponer artefactos y código, pero el responsable humano MUST aprobar alcance, arquitectura, cambios constitucionales, dependencias nuevas, operaciones destructivas y uso de credenciales reales. MUST NOT afirmarse que una prueba fue ejecutada sin evidencia.

## Governance

La Constitution prevalece sobre instrucciones de implementación contradictorias, sin sustituir los requisitos obligatorios del curso. Cada modificación MUST registrar justificación, impacto en artefactos, aprobación humana, versión, fecha y trazabilidad Git.

Las excepciones a reglas negociables MUST registrar alcance, riesgos, medidas compensatorias y condición de cierre; no pueden eliminar requisitos del curso ni eludir principios NON-NEGOTIABLE.

### Versioning Policy

- MAJOR: cambios incompatibles en principios u obligaciones existentes, incluida su eliminación.
- MINOR: nuevas obligaciones o principios compatibles con los existentes, o ampliaciones materiales compatibles.
- PATCH: aclaraciones o correcciones sin cambio normativo.

### Compliance Review

Cada revisión de Pull Request MUST comprobar cumplimiento constitucional. Aprobar un artefacto SDD no implica que la implementación o las pruebas ya hayan sido realizadas.

**Version**: 1.0.0 | **Ratified**: 2026-12-14 | **Last Amended**: 2026-12-14
