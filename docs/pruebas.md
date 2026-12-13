# Registro de pruebas

Los resultados esperados están escritos y subidos **antes** de ejecutar. Los resultados obtenidos los escribe `pruebas/correr_pruebas.py` con lo que devuelve el sistema real. Las respuestas completas de cada corrida quedan en `pruebas/resultados/`.

## Entorno y procedimiento

- **Cómo repetir:** con n8n prendido y el workflow publicado, desde la carpeta del proyecto:
  1. `python pruebas/correr_pruebas.py base`: línea de base e integración.
  2. Agregar las dos reglas al prompt en n8n y publicar.
  3. `python pruebas/correr_pruebas.py mejora`: repite las consultas y compara.
  4. `python pruebas/correr_pruebas.py tecnicas`: comprobaciones técnicas y pruebas automáticas.
- **Copia de datos:** cada corrida usa su propio archivo de estado (`data/state_base.json`, `data/state_mejora.json` y `data/state_prueba.json`) y una copia temporal del inbox, así ninguna prueba pisa a otra. No se registran claves.

<!-- inicio:entorno -->
Se completa al correr `python pruebas/correr_pruebas.py base`.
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

### Línea de base

<!-- inicio:base -->
Se completa al correr `python pruebas/correr_pruebas.py base`.
<!-- fin:base -->

### Integración

<!-- inicio:integracion -->
Se completa al correr `python pruebas/correr_pruebas.py base`.
<!-- fin:integracion -->

### Comprobaciones técnicas

<!-- inicio:tecnicas -->
Se completa al correr `python pruebas/correr_pruebas.py tecnicas`.
<!-- fin:tecnicas -->

## Comparación de una mejora

**Cambio:** agregamos al prompt dos reglas de la política de la consigna que faltaban:

```text
- Si la documentación no menciona algo, no afirmes que no existe ni que no va a estar disponible: derivá la consulta.
- Si la consulta tiene varios temas, elegí como category el tema principal.
```

**Por qué:** sin la primera regla, el modelo puede contestar "no" cuando la documentación solo dice que no hay información (consultas 009 y 011). La segunda la pide la consigna para las consultas con varios temas.

<!-- inicio:mejora -->
Se completa al correr `python pruebas/correr_pruebas.py mejora`.
<!-- fin:mejora -->

## Limitaciones

<!-- inicio:limitaciones -->
Se completa al correr `python pruebas/correr_pruebas.py base`.
<!-- fin:limitaciones -->
