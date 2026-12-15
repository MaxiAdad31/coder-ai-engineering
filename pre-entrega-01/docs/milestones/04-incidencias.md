## Incidencias y acciones correctivas

### INC-001 — Duplicación accidental de feature

- Causa: ejecución repetida de `create-new-feature.sh`.
- Impacto: creación de la feature 002 y modificación de la referencia persistente.
- Acción correctiva: respaldo externo, retiro de la feature duplicada y restauración del contexto de la feature 001.
- Validación de recuperación: 17/17 controles exitosos.
- Pérdida de información detectada: ninguna.
- Impacto sobre el historial Git: ninguno detectado.
- Estado: RESOLVED.

### Acción preventiva

Incorporar validaciones de existencia antes de ejecutar operaciones de creación de features.

### Mejora metodológica

Alineación de `checklist-template.md` con el principio constitucional II, diferenciando la validación de requisitos de la ejecución de pruebas TDD según la etapa SDD.

## INC-002 — Inconsistencia de revisión de la especificación

- **Etapa:** 04 — Specify & Clarify.
- **Feature:** 001-unified-async-llm-client.
- **Branch:** pre-entrega/01.
- **Fecha:** 2026-12-14.
- **Estado:** RESOLVED.

### Descripción

La validación estructural detectó que el archivo instalado en el repositorio correspondía a la revisión 1, aunque se esperaba la revisión 2.

Adicionalmente, el procedimiento de recuperación presentó un fallo por una diferencia entre el nombre esperado del validador y el nombre real del archivo descargado.

### Causa confirmada

- El archivo instalado conservaba el SHA-256 de la revisión 1.
- El validador descargado se denominaba `validate_spec-v2.py`, mientras que el procedimiento esperaba `validate_spec_v2.py`.
- El procedimiento inicial utilizaba condiciones que podían finalizar sin emitir un mensaje de error descriptivo.
- No se determinó la operación exacta que dejó instalada la revisión anterior.

### Acciones correctivas

- Verificación SHA-256 de ambas revisiones y del validador.
- Corrección de las rutas de los archivos.
- Incorporación de mensajes explícitos de error.
- Respaldo de ambas revisiones y del archivo previo a la instalación.
- Instalación controlada de la revisión 2.
- Validación estructural del archivo instalado.
- Comparación automatizada de identificadores entre revisiones.

### Evidencias de resolución

| Control | Resultado |
|---|---|
| Validación estructural de origen | 37/37 |
| Validación estructural del destino | 37/37 |
| Preservación de identificadores | 7/7 |
| Identificadores eliminados | 0 |
| Identificadores incorporados | 22 |
| Líneas de la revisión instalada | 336 |
| Integridad SHA-256 | PASS |
| Recuperación | SUCCESS |

SHA-256 de la revisión 2 instalada:

`28762c398c05f69c157da5009f4e5b24f13127b3f2acb0ee29ab756df3383015`

### Impacto

No se detectó pérdida de identificadores ni de archivos de referencia. No se modificaron la Constitution, el alcance aprobado ni la estrategia de ramas.

### Acciones preventivas

- Utilizar rutas explícitas y nombres de archivo inequívocos.
- Verificar la integridad antes y después de incorporar revisiones.
- Generar respaldos antes de reemplazar documentos.
- Evitar validaciones que finalicen silenciosamente.
- Validar siempre el archivo instalado dentro del repositorio.

### Conclusión

Incidencia técnica resuelta. La revisión 2 queda habilitada para completar el checklist de calidad y la posterior aprobación humana de la baseline funcional.

## INC-003 — Persistencia incorrecta del checklist de requisitos

- **Fecha:** 2026-12-15.
- **Etapa:** 04 — Specify & Clarify.
- **Feature:** 001-unified-async-llm-client.
- **Estado:** RESOLVED.

### Descripción

La validación inicial del checklist obtuvo 0/7 controles exitosos.

### Causa raíz

El archivo `requirements.md` contenía los comandos de terminal utilizados para crear y editar el documento, en lugar del contenido Markdown del checklist.

El diagnóstico confirmó un archivo de 111 bytes y tres líneas, sin identificadores CHK ni evidencias de validación.

### Acción correctiva

- Respaldo del archivo anterior.
- Generación directa del contenido Markdown desde la terminal.
- Incorporación de los 36 controles.
- Validación de identificadores, estados y evidencias.
- Confirmación humana de los 35 controles previos a la aprobación.

### Evidencias

- Tamaño del checklist recuperado: 2772 bytes.
- Controles definidos: 36.
- Controles previos completados: 35.
- Único control pendiente antes de la aprobación: CHK-036.
- Validación: 7/7.
- Resultado: READY FOR HUMAN APPROVAL.

### Impacto

Sin modificaciones en la especificación funcional, las decisiones Clarify ni la Constitution.

### Acción preventiva

Diferenciar los comandos que deben ejecutarse en la terminal del contenido que debe persistirse en los archivos. Validar los documentos inmediatamente después de su incorporación.

### Conclusión

## INC-004 — Falso negativo en la validación de preservación funcional

- Fecha: 2026-12-15.
- Etapa: 04 — Specify & Clarify.
- Feature: 001-unified-async-llm-client.
- Estado: RESOLVED.

### Descripción

La comparación estricta posterior a la aprobación humana informó diferencias fuera de la sección Approval.

### Causa raíz

El procedimiento de actualización documental introdujo un salto de línea adicional antes de la sección Approval. El validador original no contemplaba esta diferencia de formato.

### Acción correctiva

Se ejecutó una comparación que conserva íntegramente el contenido funcional y normaliza exclusivamente el estado documental y los saltos de línea finales del bloque comparado.

También se verificaron los hashes SHA-256 y la correspondencia entre el archivo local y el commit de baseline.

### Evidencia

- Validación estructural: 37/37.
- Preservación funcional: VERIFIED.
- Baseline commit: bb0590e46233d4cf35d0b47bd46a39a79cd39ef1.
- Cambios funcionales no autorizados: 0.

### Impacto

No se modificaron los requisitos, decisiones Clarify, escenarios de aceptación ni matrices de trazabilidad.

No fue necesario revertir ni modificar el commit de aprobación.

### Acción preventiva

Separar las modificaciones documentales de las funcionales y contemplar diferencias de formato estrictamente delimitadas en las comparaciones automatizadas.
