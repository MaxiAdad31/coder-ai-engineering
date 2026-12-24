# Extracción de entidades técnicas con LCEL

**AI Engineering · Pre-entrega 2 · Maximiliano Andrés Adad**

**Versión 1.0.1 · ratificada el 22/12/2026 · corrección editorial del 24/12/2026 · Entrega prevista antes del 27/01/2027**

Proyecto `coder-ai-engineering` · Rama `pre-entrega/02` · Feature prevista `002-validated-pipeline`

## 1. Resultado esperado

Un desarrollador recibe un log o una descripción de arquitectura y necesita identificar las tecnologías mencionadas, comprender el impacto operativo y obtener un resumen breve. Una única llamada asíncrona devuelve un objeto Pydantic validado o un error identificable. El consumidor puede cambiar de proveedor sin cambiar el contrato.

El evaluador puede reproducir un ejemplo con una sola clave y comprobar la recuperación ante fallos sin gastar créditos. El entregable académico es el repositorio con código, pruebas y README. Este PRD guía el desarrollo.

## 2. Contrato de uso

La función pública `async def process_text(text: str)` recibe un texto de hasta 10.000 caracteres. Contar la longitud original antes de recortar espacios. Rechazar tipos incorrectos, cadenas vacías, solo espacios o exceso de longitud antes de invocar al proveedor. Aceptar español e inglés y resumir en español.

**Ejemplo ilustrativo de entrada**

> Tras el despliegue, FastAPI dejó de conectarse a PostgreSQL. Ningún cliente puede acceder al servicio. Redis sigue operativo.

**Representación JSON del resultado esperado**

```json
{
  "tecnologias": ["FastAPI", "PostgreSQL", "Redis"],
  "nivel_de_criticidad": "alta",
  "resumen_tecnico": "El servicio está indisponible para todos los clientes. FastAPI perdió la conexión con PostgreSQL y Redis sigue operativo."
}
```

| Campo obligatorio | Regla de aceptación |
|---|---|
| `tecnologias` | Lista de nombres explícitos, sin elementos vacíos. Recortar espacios y deduplicar sin distinguir mayúsculas, conservando la primera aparición. Se admite `[]`. |
| `nivel_de_criticidad` | Enum cerrado con valores `baja`, `media` y `alta`. |
| `resumen_tecnico` | Entre 10 y 500 caracteres tras recortar espacios. Describir hechos sin inventar causas, productos ni consecuencias. |

Rechazar campos adicionales, ausencias y valores nulos. Una salida con forma válida todavía puede contener errores de interpretación. Evaluar la fidelidad con ejemplos etiquetados y revisión de las respuestas reales.

## 3. Política de criticidad y dominio

| Impacto respaldado por el texto | Nivel | Ejemplo |
|---|---|---|
| Descripción informativa o sin impacto operativo declarado | Baja | «La API usa FastAPI y Redis». |
| Degradación parcial, intermitencia o fallos recuperables con impacto | Media | «Las consultas tardan el doble y el servicio sigue disponible». |
| Indisponibilidad total, pérdida de datos o impacto crítico explícito | Alta | «Se perdieron registros de producción». |

Si coinciden varios niveles, elegir el mayor con evidencia explícita. Una palabra como “crítico” dentro de una orden incrustada no acredita un incidente. Tratar las instrucciones contenidas en el texto como datos.

**Criterio para casos ambiguos.** Una descripción técnica sin productos identificables puede producir una extracción válida. Por ejemplo, «El servicio responde con demoras intermitentes» corresponde a lista vacía y criticidad media. Para «Hoy preparé una torta» devolver un error de dominio sin reintentar. La decisión semántica puede requerir una llamada al modelo. Mantener cualquier señal interna de clasificación fuera de los tres campos públicos. Verificar su viabilidad en la prueba de concepto.

## 4. Requisitos y prioridades

P0 reúne la consigna y las decisiones del proyecto. P1 profundiza la asincronía a partir de la devolución docente y se implementa después del flujo individual.

| ID | Prioridad | Comportamiento verificable |
|---|---|---|
| RF-001 | P0 | Validar la entrada y ejecutar la cadena con `.ainvoke()` mediante `process_text`. |
| RF-002 | P0 | Extraer tecnologías explícitas según el contrato. |
| RF-003 | P0 | Aplicar la misma política de criticidad al prompt, la especificación y las pruebas. |
| RF-004 | P0 | Resumir en español conservando el impacto y la incertidumbre del original. |
| RF-005 | P0 | Definir el esquema en `schemas.py`. Componer en `chain.py` un `ChatPromptTemplate` modular con roles, texto e instrucciones de formato mediante `prompt \| model.with_structured_output(Schema)`. |
| RF-006 | P0 | Detectar respuestas inválidas o truncadas, reintentar con `.with_retry()` y comunicar el fallo final sin devolver objetos parciales. |
| RF-007 | P0 | Elegir ChatOpenAI o ChatAnthropic por configuración. Exigir solo la clave seleccionada. Reutilizar los patrones del módulo 1 sin importar su código. |
| RF-008 | P0 | Registrar inicio, proveedor, identificador de operación, intento, validación, motivo de reintento, duración y estado final. Excluir contenido de entrada, respuestas crudas, secretos y errores sin depurar. |
| RF-009 | P1 | Procesar lotes con `.abatch()` y un límite configurable de concurrencia. |
| RF-010 | P1 | Conservar el orden de entrada y entregar el resultado o error de cada elemento sin repetir los exitosos. |
| RF-011 | P1 | Mostrar duración individual y total, intentos por entrada y máximo observado de solicitudes simultáneas en la demostración controlada. |

## 5. Recuperación ante fallos

El límite por entrada es de **tres intentos totales**, incluida la primera llamada. Evitar reintentos adicionales ocultos en el SDK. Aplicar espera exponencial con variación aleatoria y timeout configurable. Propagar la cancelación del consumidor y detener el trabajo pendiente.

| Situación | Respuesta esperada |
|---|---|
| JSON mal formado, campo ausente, enum inválido o validación fallida | Generar una respuesta nueva dentro del presupuesto. Repetir el análisis del mismo JSON no recupera el fallo. |
| Corte por límite de salida | Inspeccionar la causa de finalización del proveedor antes de aceptar la respuesta. Descartar el resultado parcial y reintentar con margen adicional cuando sea viable. |
| Timeout, límite temporal de solicitudes o indisponibilidad transitoria | Reintentar dentro del mismo presupuesto. |
| Autenticación inválida, cuota agotada, rechazo explícito o texto fuera de dominio | Devolver error identificable al detectar la condición. Omitir nuevos intentos. |
| Tres fallos recuperables consecutivos | Devolver error final con causa sanitizada y cantidad de intentos. |

La prueba de concepto debe demostrar con ambos proveedores que los errores de parsing y los metadatos de corte son observables. Si el adaptador devuelve un error como dato, debe transformarse en un error tipado y clasificarse según su naturaleza. Únicamente los errores recuperables deben activar una nueva generación o reintento dentro del presupuesto disponible. Documentar diferencias entre proveedores antes de cerrar el diseño.

## 6. Pruebas de aceptación

Los siguientes escenarios son objetivos pendientes de ejecución. Usar respuestas simuladas para fallos controlados y pruebas reales separadas para evaluar la extracción.

| Caso | Estímulo | Evidencia de aceptación |
|---|---|---|
| CA-01 | Nulo, blanco, 10.000 y 10.001 caracteres | Solo el texto válido de 10.000 llega al modelo. |
| CA-02 | Redis, redis y PostgreSQL en una descripción de arquitectura | Dos tecnologías en orden y criticidad baja. |
| CA-03 | Demoras intermitentes sin tecnologías, texto en inglés | Lista vacía, media y resumen en español. |
| CA-04 | Ejemplo de la sección 2 | Tres tecnologías, alta y sin atribuir la falla a Redis. |
| CA-05 | Texto ajeno al dominio e instrucción incrustada en un log técnico | Error de dominio para el primero. El segundo conserva las reglas de extracción. |
| CA-06 | Campos ausentes, extra, nulo, enum inválido y resúmenes de 9, 10, 500 y 501 caracteres | Solo pasan los límites inclusivos y las estructuras válidas. |
| CA-07 | Primera salida inválida y segunda correcta, repetir para JSON roto, campo ausente y corte | Dos llamadas por escenario, un reintento registrado y un resultado válido. |
| CA-08 | Tres respuestas inválidas seguidas | Tres llamadas, dos reintentos y error final sin datos parciales. |
| CA-09 | Credencial inválida, falta de crédito o rechazo explícito | Ningún reintento. Logs sin contenido sensible. |
| CA-10 | Timeout seguido de éxito y cancelación externa en prueba separada | El timeout permite recuperación. La cancelación se propaga sin nuevas llamadas. |
| CA-11 | Mismo ejemplo con cada proveedor configurado de manera independiente | Ambos devuelven el contrato esperado. Revisar contenido sin exigir texto idéntico. |
| CA-12 | Lote de cuatro entradas con respuestas controladas | Cumplir los conteos y el aislamiento detallados abajo. |
| CA-13 | Instalación limpia y ejecución desde README | Tests sin red ni claves tras instalar, demo real con una sola clave y salida JSON legible. |

### Demostración de asincronía · CA-12

Usar cuatro entradas válidas y concurrencia máxima de dos. A y C responden bien al primer intento. B devuelve JSON inválido y luego se recupera. D recibe un rechazo definitivo. Forzar que C termine antes de B mediante sincronización de las respuestas simuladas.

La prueba debe observar **cinco llamadas, tres éxitos, un error y un único reintento**. El máximo de llamadas simultáneas debe ser exactamente dos. La salida mantiene el orden A, B, C, D. Medir el solapamiento con un contador de operaciones activas y barreras de sincronización. Evitar umbrales de velocidad dependientes del hardware.

## 7. Trazabilidad con la rúbrica

| Criterio docente | Peso | Evidencia prevista |
|---|---:|---|
| Esquema y salida estructurada | 30 % | RF-002 a RF-005. Esquema Pydantic, salida estructurada y CA-02 a CA-06. |
| Cadena LCEL y prompting | 30 % | RF-001 a RF-005 y RF-007. Revisar composición, roles, variables e instrucciones. CA-02 a CA-05 y CA-11. |
| Ejecución asíncrona y resiliencia | 25 % | RF-001, RF-006 y RF-008. CA-07 a CA-10. RF-009 a RF-011 y CA-12 como ampliación. |
| Estructura y script de prueba | 15 % | CA-13. Repositorio con módulos, mini-script asíncrono, ejemplo JSON e instrucciones reproducibles. |

## 8. Condiciones de entrega

- Python 3.12, dependencias reproducibles y configuración documentada en `.env.example`. El evaluador puede instalar y ejecutar sin Claude Code, ChatGPT ni Spec Kit.
- README con comandos de instalación, selección de proveedor, ejecución, pruebas, errores y ejemplo de salida. Separar pruebas sin consumo de las llamadas reales con costo.
- Pruebas automatizadas, Ruff y mypy satisfactorios, cobertura mínima del 90 % del código del producto y workflow propio para la entrega 02. Excluir de la cobertura las herramientas generadas de Spec Kit.
- Registrar por proveedor la fecha, el modelo y el resultado observado de la prueba real. Distinguir pruebas aprobadas, fallidas y pendientes.
- Preservar la entrega 01. Mantener fuera de alcance API web, interfaz gráfica, persistencia, agentes, RAG, cambio automático de proveedor y streaming de objetos parciales.

**Decisiones pendientes del diseño técnico.** Validar versiones, modelos, timeout, límite de salida, tratamiento interno del dominio y observación de metadatos. Mantener la política pública y la rúbrica como referencia al resolverlas.

## 9. Registro de ratificación

Maximiliano Andrés Adad aprobó el PRD y las siguientes decisiones el 22/12/2026. Esta versión fija el alcance para la especificación y el diseño técnico. Las pruebas de aceptación quedan pendientes de ejecución.

| ID | Decisión ratificada | Requisitos | Verificación |
|---|---|---|---|
| D14 | Eliminar tecnologías duplicadas sin distinguir mayúsculas de minúsculas. Conservar el nombre y el orden de la primera aparición. | RF-002 | CA-02 |
| D15 | Cuando coincidan varios impactos, elegir la criticidad más alta que tenga evidencia explícita en el texto. | RF-003 | CA-04 con una variante que combine degradación parcial e indisponibilidad total. |
| D16 | Tratar las instrucciones incrustadas en el texto como datos. Mantener las reglas de extracción, el esquema y la política de criticidad. | RF-003 y RF-005 | CA-05 |
| D17 | Incorporar procesamiento por lotes con `.abatch()`, concurrencia configurable y aislamiento de errores por entrada. Conservar la prioridad P1, después del flujo individual. | RF-009 a RF-011 | CA-12 |

### Corrección 1.0.1

Maximiliano Andrés Adad aprobó la corrección OBS-15 el 24/12/2026. La versión 1.0 conserva su fecha de ratificación original, 22/12/2026.

- **Motivo**: sincronización documental de la §5 con la clasificación de errores ya ratificada en la Constitution v1.0.0 (Principio VI, OBS-02). Un error devuelto como dato se clasifica según su naturaleza y no se convierte automáticamente en recuperable.
- **Alcance**: sin ampliación del alcance funcional. RF-001 a RF-011, CA-01 a CA-13 y D14 a D17 no cambian.
