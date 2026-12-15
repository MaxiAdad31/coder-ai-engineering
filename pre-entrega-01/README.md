# Pre-entrega 01 - Unified Async LLM Client

## Objetivo

Construir un cliente unificado y asincrono para interactuar
con diferentes proveedores de modelos de lenguaje (LLM),
aplicando buenas practicas de ingenieria de software.

## Autor

Maximiliano Andres Adad

## Curso

AI Engineering

## Estado

Constitution - Ratificada.

Version constitucional: 1.0.0
Fecha de ratificacion: 2026-12-14.

## Alcance preliminar

- Cliente asincrono unificado.
- Integracion con OpenAI y Anthropic.
- Abstraccion de proveedores.
- Validacion de datos mediante Pydantic.
- Respuestas completas y streaming.
- Manejo de errores y resiliencia.
- Pruebas automatizadas.

El alcance definitivo sera establecido en la especificacion
funcional del proyecto.

## Metodologia

Spec Driven Development (SDD), utilizando GitHub Spec Kit 1.5.0.

### Flujo de trabajo

1. Constitution
2. Specify
3. Clarify
4. Plan
5. Checklist
6. Tasks
7. Analyze
8. Implement
9. Validate

## Activacion del contexto SDD

Desde la raiz del repositorio:

```bash
cd pre-entrega-01
source ./activate-sdd.sh
```

## Configuracion de Spec Kit

- Version: 1.5.0
- Integracion: generic
- Scripts: Bash
- Asistente: ChatGPT
- Ejecucion: Terminal

La raiz SDD se establece mediante SPECIFY_INIT_DIR.

No se requieren repositorios Git anidados ni modificaciones
sobre los scripts originales de Spec Kit.

## Estructura inicial

- .agent/: instrucciones del asistente.
- .specify/: infraestructura SDD.
- activate-sdd.sh: activacion del contexto.
- README.md: documentacion del proyecto.

## Versionado

- Branch de desarrollo: pre-entrega/01
- Branch estable: main
- Integracion mediante Pull Request.

## Seguridad

Las claves de API y credenciales no deben versionarse.

## Instalacion y ejecucion

Pendiente de la etapa Development Environment.

## Constitution

El proyecto se rige por seis principios constitucionales:

1. Specification First.
2. Test First & Traceability.
3. Modularity & Simplicity.
4. Async & Type Safety.
5. Security & Resilience.
6. Quality & Reproducibility.

La Constitution establece las reglas obligatorias de
ingenieria, calidad, seguridad y gobernanza del proyecto.

Documento normativo:
[Constitution v1.0.0](.specify/memory/constitution.md)

### Quality Gates

- TDD obligatorio para comportamiento funcional.
- Cobertura minima del 85%.
- Pruebas automatizadas exitosas.
- Ruff sin errores.
- GitHub Actions exitoso.
- Pruebas manuales con OpenAI y Anthropic.
- Ausencia de credenciales versionadas.

## Estado del proyecto

**Etapa actual:** 04 — Specify & Clarify.  
**Estado:** Baseline funcional aprobada.  
**Feature:** 001-unified-async-llm-client.  
**Specification revision:** 2.  
**Constitution:** v1.0.0.

| Indicador | Resultado |
|---|---:|
| Historias de usuario | 6 |
| Requisitos funcionales | 24 |
| Requisitos no funcionales | 12 |
| Escenarios de aceptación | 31 |
| Casos límite | 23 |
| Criterios de éxito | 12 |
| Decisiones Clarify | 20/20 |
| Observaciones resueltas | 6/6 |
| Validación estructural | 37/37 |
| Preservación de identificadores | 7/7 |
| Checklist de calidad | 36/36 |

### Artefactos de referencia

- [Constitution v1.0.0](.specify/memory/constitution.md)
- [Especificación funcional aprobada](specs/001-unified-async-llm-client/spec.md)
- [Checklist de calidad de requisitos](specs/001-unified-async-llm-client/checklists/requirements.md)
- [ADR-0001 — SDD Project Structure](docs/adr/0001-sdd-project-structure.md)
- [Milestone 03 — Constitution](docs/milestones/03-constitution.md)
- [Registro de incidencias de etapa 04](docs/milestones/04-incidencias.md)

### Próximo paso

Completar el versionado y cierre formal de la etapa 04.

La etapa 05 — Plan & Design permanece pendiente de autorización explícita.