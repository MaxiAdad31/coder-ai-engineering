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