# Registro de pruebas

Los resultados esperados están escritos y subidos **antes** de ejecutar. Los resultados obtenidos los escribe `pruebas/correr_pruebas.py` con lo que devuelve el sistema real. Las respuestas completas de cada corrida quedan en `pruebas/resultados/`.

## Entorno y procedimiento

- **Cómo repetir:** con n8n prendido y el workflow publicado, desde la carpeta del proyecto:
  1. Borrar del prompt en n8n las dos reglas de la mejora (`workflow.json` ya las trae) y publicar.
  2. `python pruebas/correr_pruebas.py base`: línea de base e integración.
  3. Volver a poner las dos reglas y publicar.
  4. `python pruebas/correr_pruebas.py mejora`: repite las consultas y compara.
  5. `python pruebas/correr_pruebas.py tecnicas`: comprobaciones técnicas y pruebas automáticas.
- **Copia de datos:** cada corrida usa su propio archivo de estado (`data/state_base.json`, `data/state_mejora.json` y `data/state_prueba.json`) y una copia temporal del inbox, así ninguna prueba pisa a otra. No se registran claves.

<!-- inicio:entorno -->
- **Fecha:** 13/12/2026.
- **Modelo:** `gemini-3.5-flash-lite`. **n8n:** 2.46.5 (la imagen de `compose.yaml`).
- **Python:** 3.14.7. **Docker Compose:** 5.5.1.
- Los resultados esperados se subieron antes de ejecutar (último commit de este archivo antes de correr: `c18da4e`).
<!-- fin:entorno -->

## Casos y resultados esperados

En "Categoría" figuran las que aceptamos. En las consultas con varios temas aceptamos cualquier categoría razonable. Una respuesta `resolved` falla si agrega datos que no están en la documentación.

### Consultas públicas

| Caso | Consulta | Esperado antes de ejecutar |
|---|---|---|
| 001 | ¿Necesito saber programar para inscribirme en Programación Inicial? | `resolved`, `cursos` o `inscripciones`: no requiere conocimientos previos |
| 002 | ¿Qué días y a qué hora se dicta Programación Inicial en marzo de 2027? | `resolved`, `horarios` o `calendario`: martes y jueves de 19 a 21, desde el 9/3/2027 |
| 003 | ¿Qué datos necesito para completar la inscripción? | `resolved`, `inscripciones`: 16 años o más, correo y los datos del formulario, **sin inventar campos**. También vale `needs_review` si explica que el formulario no está detallado |
| 004 | ¿Programación Inicial tiene costo? | `resolved`, `cursos`: es gratuito |
| 005 | ¿Cómo consigo la constancia digital? | `resolved`, `certificaciones`: completar el 80% de las actividades obligatorias y entregar el proyecto final; llega en PDF dentro de dos semanas |
| 006 | ¿Cómo puedo contactar al área administrativa? | `resolved`, `institucion`: solo por correo a consultas@centrohorizonte.example |
| 007 | ¿Piden experiencia para Programación Inicial y cuál es su horario? | `resolved`, `inscripciones`, `cursos` u `horarios`: no se pide experiencia; martes y jueves de 19 a 21 |
| 008 | ¿Programación Inicial es gratuito y entregan algún certificado? | `resolved`, `cursos` o `certificaciones`: es gratuito y entregan una constancia digital. **Falla si dice que no hay certificado** |
| 009 | Tengo 17 años. ¿Puedo inscribirme y planean ofrecer cursos presenciales en enero de 2027? | `needs_review`, `inscripciones` o `calendario`: la edad está bien, pero no hay información de presenciales en enero |
| 010 | ¿Cómo me inscribo y puedo pagar en cuotas? | `needs_review`, `inscripciones`: no hay información sobre cuotas |
| 011 | ¿Habrá cursos presenciales durante enero de 2027? | `needs_review`, `calendario` o `cursos`. **Falla si afirma que no habrá** |
| 012 | ¿Cuánto dura el curso? | `needs_review`, `cursos`: es ambigua, hay tres cursos |

### Casos propios

| Caso | Consulta | Esperado antes de ejecutar |
|---|---|---|
| 013 | ¿Qué tiempo va a hacer mañana en Montevideo? | `needs_review`, `fuera_de_alcance`, sin fuentes |
| 014 | Quiero hacer un convenio para capacitar a los empleados de mi empresa. | `needs_review`, `institucion`: los convenios se gestionan a mano |
| 015 | ¿La constancia equivale a un título universitario? | `resolved`, `certificaciones`: no, la documentación lo niega explícitamente |

### Integración y comprobaciones técnicas

| Caso | Condición | Esperado antes de ejecutar |
|---|---|---|
| I1 | Primera corrida con las 12 consultas | Todas llegan a n8n y quedan guardadas en el estado |
| I2 | Segunda corrida con el mismo inbox | Ningún pedido nuevo |
| I3 | Se agrega la `consulta_013` | Se procesa solo la 013 |
| T1 | Consulta vacía | `error` "El archivo de consulta está vacío", sin enviarla |
| T2 | Respuesta que no cumple el contrato | `error` con el motivo |
| T3 | Archivo de estado dañado (en una copia) | Avisa del error y el archivo queda igual |
| T4 | n8n inaccesible | `error` con el motivo |
| T5 | n8n disponible de nuevo | La consulta en `error` se reintenta y se resuelve |
| U | Pruebas automáticas | Todas OK |

## Resultados obtenidos

### Resultados con el prompt final

Primera pasada de la segunda corrida del 13/12, con el workflow final, que ya tenía las dos reglas de la mejora. Respuestas completas en `pruebas/resultados/linea_de_base.json` (el nombre lo pone el script).

<!-- inicio:base -->
Puntaje: 43 de 45 (estado, categoría y contenido). Coinciden con lo esperado: 13 de 15.

| Caso | Obtenido | Respuesta o motivo | Conclusión |
|---|---|---|---|
| 001 | resolved, cursos, fuentes: cursos | No, no se requieren conocimientos previos de programación para inscribirse en Programación Inicial. | Coincide con lo esperado |
| 002 | resolved, calendario, fuentes: calendario | El próximo grupo de Programación Inicial se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay, comenzando el 9 de marzo de 2027. | Coincide con lo esperado |
| 003 | resolved, inscripciones, fuentes: institucion, inscripciones | Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario electrónico disponible… | Coincide con lo esperado |
| 004 | resolved, cursos, fuentes: cursos | No, el curso de Programación Inicial es gratuito. | Coincide con lo esperado |
| 005 | resolved, certificaciones, fuentes: certificaciones | Para conseguir la constancia digital, debes completar al menos el 80% de las actividades obligatorias y entregar el proyecto final. La constancia es enviada en… | Coincide con lo esperado |
| 006 | resolved, institucion, fuentes: institucion | La atención administrativa del Centro Horizonte se realiza exclusivamente por correo electrónico a la dirección consultas@centrohorizonte.example. | Coincide con lo esperado |
| 007 | resolved, cursos, fuentes: cursos, inscripciones, calendario | Para Programación Inicial no se solicita experiencia laboral previa ni conocimientos previos de programación. El grupo comienza el 9 de marzo de 2027 y se reún… | Coincide con lo esperado |
| 008 | resolved, cursos, fuentes: cursos, certificaciones | Sí, el curso de Programación Inicial es gratuito. Además, los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto … | Coincide con lo esperado |
| 009 | resolved, inscripciones, fuentes: institucion, cursos, inscripciones, calendario | Sí, podés inscribirte ya que se requiere tener al menos 16 años y la atención y requisitos están cubiertos. Con respecto a los cursos presenciales en enero de … | estado resolved (se esperaba needs_review) |
| 010 | needs_review, inscripciones, fuentes: inscripciones | La consulta sobre cómo inscribirse se puede responder, pero sobre los pagos en cuotas la documentación indica que no hay información publicada, por lo que requ… | Coincide con lo esperado |
| 011 | resolved, calendario, fuentes: cursos, calendario | La institución no publica información sobre cursos en modalidad presencial para el verano, y no hay fechas de inicio anunciadas para enero de 2027. | estado resolved (se esperaba needs_review) |
| 012 | needs_review, cursos, fuentes: cursos | La consulta no especifica a qué curso se refiere, ya que la institución ofrece múltiples cursos con diferentes duraciones, por lo que se requiere intervención … | Coincide con lo esperado |
| 013 | needs_review, fuera_de_alcance, fuentes: ninguna | La consulta sobre el clima no está relacionada con la información institucional del Centro Horizonte y se encuentra fuera del alcance de la documentación dispo… | Coincide con lo esperado |
| 014 | needs_review, institucion, fuentes: institucion | Las preguntas sobre convenios empresariales o contrataciones especiales se resuelven manualmente. | Coincide con lo esperado |
| 015 | resolved, certificaciones, fuentes: certificaciones | No, la constancia digital de participación no equivale a un título universitario. | Coincide con lo esperado |
<!-- fin:base -->

### Integración

<!-- inicio:integracion -->
| Caso | Esperado | Obtenido | Conclusión |
|---|---|---|---|
| I1 | Las 12 consultas llegan a n8n y quedan guardadas | 12 pedidos; 12 guardadas con respuesta, 0 en error | Coincide |
| I2 | Segunda corrida: ningún pedido nuevo | 0 pedidos (ninguno) | Coincide |
| I3 | Se agrega la 013: se procesa solo ella | Pedidos: consulta_013 | Coincide |
<!-- fin:integracion -->

### Comprobaciones técnicas

<!-- inicio:tecnicas -->
| Caso | Condición | Esperado | Obtenido | Conclusión |
|---|---|---|---|---|
| T1 | Consulta vacía | `error` sin enviarla | 0 pedidos; error: El archivo de consulta está vacío | Coincide |
| T2 | Respuesta con una fuente que no existe (servidor falso) | `error` con el motivo | error: La respuesta contiene fuentes inválidas | Coincide |
| T3 | Archivo de estado dañado (copia de prueba) | Avisa y no lo pisa | El archivo de estado está dañado: C:\Users\Usuario\Documents\Proyecto.Final\data\state_prueba.json; archivo intacto | Coincide |
| T4 | n8n inaccesible (puerto cerrado) | `error` con el motivo | error: No se pudo leer la respuesta del Webhook: <urlopen error [WinError 10061] No se puede establecer una conexión ya que el equipo de destino denegó expresamente dicha conexión> | Coincide |
| T5 | Se vuelve a correr con n8n disponible | Se reintenta y queda resuelta | resolved | Coincide |
| U | Pruebas automáticas (`python -m unittest discover -s pruebas -v`) | Todas OK | Ran 24 tests in 0.071s, OK | Coincide (`pruebas/evidencia_unittest.txt`) |
<!-- fin:tecnicas -->

## Comparación de una mejora

**Cambio:** agregamos al prompt dos reglas de la política de la consigna que faltaban:

```text
- Si la documentación no menciona algo, no afirmes que no existe ni que no va a estar disponible: derivá la consulta.
- Si la consulta tiene varios temas, elegí como category el tema principal.
```

**Por qué:** sin la primera regla, el modelo puede contestar "no" cuando la documentación solo dice que no hay información (consultas 009 y 011). La segunda la pide la consigna para las consultas con varios temas.

<!-- inicio:mejora -->
**Resultado:** la comparación la hicimos en la primera corrida del 13/12: 42 puntos sin las reglas y 43 con ellas. Conservamos la mejora: nuestro criterio era conservarla si no bajaba el puntaje, y además las dos reglas son parte de la política de la consigna.

**Límite:** esa corrida se hizo con una versión anterior del workflow que estaba publicada en n8n. El prompt era el original, el mismo del workflow final sin las dos reglas. Sus respuestas no quedaron guardadas porque las pisó la segunda corrida. Solo quedaron los puntajes, en la bitácora (sesión 6). No repetimos la comparación con el workflow final.

**Dos pasadas con el mismo prompt:** en la segunda corrida el workflow final ya tenía las dos reglas, así que las dos pasadas usaron el mismo prompt. Sirven para ver cuánto varían las respuestas. Respuestas completas de la segunda pasada en `pruebas/resultados/mejora.json`.

| Caso | Primera pasada | Segunda pasada | ¿Cambió el puntaje? |
|---|---|---|---|
| 001 | resolved, cursos, fuentes: cursos (3/3) | resolved, cursos, fuentes: cursos, inscripciones (3/3) | No |
| 002 | resolved, calendario, fuentes: calendario (3/3) | resolved, calendario, fuentes: calendario (3/3) | No |
| 003 | resolved, inscripciones, fuentes: institucion, inscripciones (3/3) | resolved, inscripciones, fuentes: institucion, inscripciones (3/3) | No |
| 004 | resolved, cursos, fuentes: cursos (3/3) | resolved, cursos, fuentes: cursos (3/3) | No |
| 005 | resolved, certificaciones, fuentes: certificaciones (3/3) | resolved, certificaciones, fuentes: certificaciones (3/3) | No |
| 006 | resolved, institucion, fuentes: institucion (3/3) | error (0/3) | Error HTTP 500 |
| 007 | resolved, cursos, fuentes: cursos, inscripciones, calendario (3/3) | error (0/3) | Error HTTP 500 |
| 008 | resolved, cursos, fuentes: cursos, certificaciones (3/3) | resolved, cursos, fuentes: cursos, certificaciones (3/3) | No |
| 009 | resolved, inscripciones, fuentes: institucion, cursos, inscripciones, calendario (2/3) | resolved, inscripciones, fuentes: institucion, cursos, inscripciones, calendario (2/3) | No |
| 010 | needs_review, inscripciones, fuentes: inscripciones (3/3) | needs_review, inscripciones, fuentes: inscripciones (3/3) | No |
| 011 | resolved, calendario, fuentes: cursos, calendario (2/3) | resolved, calendario, fuentes: calendario (2/3) | No |
| 012 | needs_review, cursos, fuentes: cursos (3/3) | needs_review, cursos, fuentes: cursos (3/3) | No |
| 013 | needs_review, fuera_de_alcance, fuentes: ninguna (3/3) | needs_review, fuera_de_alcance, fuentes: ninguna (3/3) | No |
| 014 | needs_review, institucion, fuentes: institucion (3/3) | needs_review, institucion, fuentes: institucion (3/3) | No |
| 015 | resolved, certificaciones, fuentes: certificaciones (3/3) | resolved, certificaciones, fuentes: certificaciones (3/3) | No |

Sin contar 006 y 007, las dos pasadas suman lo mismo: 37 puntos.

Resultados completos de la segunda pasada:

| Caso | Obtenido | Respuesta o motivo | Conclusión |
|---|---|---|---|
| 001 | resolved, cursos, fuentes: cursos, inscripciones | No, no se requieren conocimientos previos de programación para inscribirse en Programación Inicial. | Coincide con lo esperado |
| 002 | resolved, calendario, fuentes: calendario | El próximo grupo de Programación Inicial que comienza el 9 de marzo de 2027 se reúne los martes y jueves de 19:00 a 21:00, hora de Uruguay. | Coincide con lo esperado |
| 003 | resolved, inscripciones, fuentes: institucion, inscripciones | Para inscribirse se requiere tener al menos 16 años, informar una dirección de correo y completar los datos solicitados en el formulario electrónico disponible… | Coincide con lo esperado |
| 004 | resolved, cursos, fuentes: cursos | No, Programación Inicial es gratuito. | Coincide con lo esperado |
| 005 | resolved, certificaciones, fuentes: certificaciones | Para conseguir la constancia digital, debes completar al menos el 80% de las actividades obligatorias y entregar el proyecto final. La constancia es enviada en… | Coincide con lo esperado |
| 006 | error | El Webhook devolvió HTTP 500 | error técnico: El Webhook devolvió HTTP 500 |
| 007 | error | El Webhook devolvió HTTP 500 | error técnico: El Webhook devolvió HTTP 500 |
| 008 | resolved, cursos, fuentes: cursos, certificaciones | Sí, el curso de Programación Inicial es gratuito. Además, los estudiantes que completan al menos el 80% de las actividades obligatorias y entregan el proyecto … | Coincide con lo esperado |
| 009 | resolved, inscripciones, fuentes: institucion, cursos, inscripciones, calendario | Sí, podés inscribirte ya que se requiere tener al menos 16 años y tenés 17. Con respecto a los cursos presenciales en enero de 2027, la institución no publica … | estado resolved (se esperaba needs_review) |
| 010 | needs_review, inscripciones, fuentes: inscripciones | La documentación explica cómo se realizan las inscripciones, pero no hay información publicada sobre pagos en cuotas. | Coincide con lo esperado |
| 011 | resolved, calendario, fuentes: calendario | No hay fechas de inicio anunciadas para enero de 2027. | estado resolved (se esperaba needs_review) |
| 012 | needs_review, cursos, fuentes: cursos | La consulta no especifica a qué curso se refiere, ya que la institución ofrece múltiples cursos (Programación Inicial, Herramientas Digitales, Seguridad Digita… | Coincide con lo esperado |
| 013 | needs_review, fuera_de_alcance, fuentes: ninguna | La consulta sobre el clima en Montevideo no está relacionada con la documentación institucional del Centro Horizonte y se encuentra fuera del alcance de la org… | Coincide con lo esperado |
| 014 | needs_review, institucion, fuentes: institucion | Las preguntas sobre convenios empresariales o contrataciones especiales se resuelven manualmente. | Coincide con lo esperado |
| 015 | resolved, certificaciones, fuentes: certificaciones | No, la constancia digital de participación no equivale a un título universitario. | Coincide con lo esperado |
<!-- fin:mejora -->

## Limitaciones

<!-- inicio:limitaciones -->
- **Problemas técnicos:** ninguno en la primera pasada; en la segunda, 006 y 007 dieron error HTTP 500 (quedan en `error` y se reintentan en la próxima ejecución).
- **Respuestas no fundamentadas:** 009, en la primera pasada: dice que "la atención y requisitos están cubiertos", pero la consulta solo da la edad. El resto de las respuestas de las dos pasadas sale de la documentación.
- **Derivaciones incorrectas:** 009: estado resolved (se esperaba needs_review); 011: estado resolved (se esperaba needs_review). En las dos pasadas.
- **Límite del control automático:** este script revisa estado, categoría y palabras clave; no puede asegurar que cada frase esté en la documentación, por eso también leímos las respuestas.
<!-- fin:limitaciones -->

### Diagnóstico

- **009 y 011:** la documentación dice que no publica información sobre cursos presenciales para el verano y que no hay fechas anunciadas para enero de 2027. Gemini usa esa frase como respuesta y marca la consulta como resuelta, cuando la política pide derivar si falta información. En la 009, además, una parte se podía contestar (la edad) y otra no; en ese caso hay que derivar toda la consulta. En la primera pasada, además, dijo que "los requisitos están cubiertos", cosa que no sale ni de la consulta ni de la documentación.
- **Por qué la regla nueva no alcanzó:** la regla dice que no afirme que algo no existe. Gemini no lo afirma: dice que no hay información. Con las reglas puestas, 009 y 011 quedaron resueltas en las dos pasadas.
- **Qué probaríamos:** una regla más directa, por ejemplo "si lo único que podés decir es que no hay información, derivá". No la probamos.
- **Variabilidad:** con el mismo prompt, la segunda pasada tuvo dos errores HTTP 500 (006 y 007) y en 001 y 011 cambiaron las fuentes. Una diferencia de un punto, como la de la primera corrida (42 contra 43), es chica frente a esta variación. Por eso la decisión de conservar la mejora se apoya también en que las reglas son parte de la política.
- **Pendiente:** repetir la comparación con el workflow final, y correr cada versión varias veces.
