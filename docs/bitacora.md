# Bitácora del equipo

## Integrantes y acuerdos

**Integrantes:** Marcos Herrera, Enzo Bartolic y Felipe Rezende.

**Quién hace qué:**

- **Marcos:** el programa en Python.
- **Enzo:** el workflow de n8n.
- **Felipe:** el diseño de la solución y las pruebas con las consultas del Centro.

**Cómo nos revisamos:** cada cambio entra por un PR, y otro integrante lo revisa antes del merge.

**Acuerdos:**

1. **Todos entendemos todo.** Para la defensa, cualquiera de los tres tiene que poder explicar el programa.
2. **La bitácora se escribe en el momento.** La actualizamos cuando terminamos una parte del trabajo.
3. **La IA se usa con control.** Evaluamos todo lo que nos da, y los pedidos más importantes quedan en `docs/prompts.md`.
4. **Trabajo en ramas.** Cada uno trabaja en su rama, y otro integrante revisa el PR antes del merge.
5. **Si cambia el diseño**, se actualiza `docs/diseno.md` y se anota en la bitácora.
6. **Cada uno sube lo suyo** desde su propia cuenta, para dejar registro.

## Registro de trabajo

### Sesión 1 — 01/12/2026: entender el problema y diseñar la solución (Tarea 0)

- **Quiénes:** Felipe, Marcos y Enzo.
- **Para qué:** entender los requerimientos del sistema, decidir qué le toca a Python, qué a n8n y qué a Gemini, y repartir el trabajo del equipo.
- **Qué hicimos:**
  - Leímos la consigna, la especificación técnica, los criterios de evaluación, la documentación del Centro Horizonte y las 12 consultas de ejemplo.
  - Armamos un primer borrador del diseño. Recorrido de una consulta: Python lee el archivo y se la manda a n8n; n8n lee la documentación y le pregunta a Gemini; Python revisa la respuesta y guarda el resultado.
  - Definimos cómo tratar los cuatro casos que pide la tarea:
    - si la documentación alcanza, se responde citando de dónde sale el dato;
    - si la pregunta es ambigua o falta información, se deriva a una persona;
    - si tiene varias preguntas y una no se puede contestar, se deriva toda;
    - si algo falla técnicamente (n8n caído, respuesta rota), Python lo anota como error y lo reintenta en la próxima ejecución.
  - Hicimos una primera lectura de las 12 consultas para ver cuáles se pueden responder y cuáles hay que derivar.
  - Propusimos un reparto de roles y una lista de acuerdos del equipo.
- **Decisiones y motivos:**
  - Repartimos el trabajo por componente: Python, n8n, y diseño y pruebas. Nos pareció más eficiente y acorde a nuestra disponibilidad.
  - Para las consultas con varias preguntas seguimos la especificación: si una parte no se puede contestar, se deriva toda. No intentamos dar respuestas parciales porque la especificación no lo pide.
- **Problemas y cómo los investigamos:**
  - La consulta sobre qué datos se necesitan para inscribirse quedó en duda. La documentación nombra la edad, el correo y "los datos del formulario", sin detallar cuáles. Queda para decidir en equipo antes de probar.
  - Faltaba decidir qué hacer con un archivo de consulta vacío, y revisar cómo funciona `call_n8n` antes de programar el manejo de errores.
- **Uso de IA y cómo lo comprobamos:** usamos Claude para analizar y comprender la consigna. Los pedidos principales quedan en `docs/prompts.md`. Lo que nos da la IA lo comprobamos con nuestro propio entendimiento de la consigna; la usamos sobre todo para sacarnos dudas, porque tiene a mano todo el texto.
- **Lo que corregimos o descartamos:** nada en esta sesión.
- **Próximos pasos:**
  - Ratificar el reparto de roles y los acuerdos. Responsable: todo el equipo.
  - Subir el borrador del diseño al repositorio como `docs/diseno.md`. Responsable: Felipe.
  - Leer la tarea 1 para preparar el entorno antes de seguir. Responsable: todo el equipo.

### Sesión 2 — 08/12/2026: entorno y programa en Python

- Marcos preparó el entorno (tarea 1): Python y Docker Compose funcionando, n8n 2.46.5 y la documentación del Centro disponible dentro del contenedor. Las versiones exactas quedan registradas en `docs/pruebas.md` al correr las pruebas.
- Problemas de configuración y cómo los resolvimos:
  - Docker no encontraba la configuración porque la terminal estaba en otra carpeta. Hay que ejecutar los comandos desde la carpeta donde está `compose.yaml`.
  - El ZIP se descomprimió con una carpeta adentro de otra. Buscamos dónde estaba `compose.yaml` y trabajamos desde ahí.
  - GitHub rechazó la primera subida porque el repositorio ya tenía un archivo. Unimos las dos historias y volvimos a subir.
- Marcos escribió `processor.py` y lo probó con un servidor falso (`pruebas/mock_webhook.py`): las respuestas rotas quedan como `error` y las consultas terminadas no se repiten. Las 23 pruebas automáticas dieron OK (`pruebas/evidencia_unittest.txt`).
- Uso de IA: Marcos usó Claude para el servidor falso y las pruebas. Todo se corrió antes de aceptarlo.
- Próximos pasos: crear la credencial de Gemini y armar el workflow. Responsable: Enzo.

### Sesión 3 — 09/12/2026: primer workflow

- Enzo configuró la credencial de Gemini en n8n y subió un primer workflow, que lee la documentación del Centro y le pregunta a Gemini, todavía con una pregunta fija (commit `34fbb8f`, PR #1).
- Enzo subió `recursos/ia_responsable.md`.
- Marcos reorganizó la bitácora (commit `7935307`).
- Próximos pasos: cambiar la pregunta fija por un Webhook y publicar el workflow.

### Sesión 4 — 10/12/2026: revisión del diseño

- Felipe simplificó el diseño y revisó el programa y el workflow contra la consigna (rama `felipe-borradores`).
- Problemas encontrados:
  - Si Gemini devuelve un campo con un tipo equivocado, `processor.py` se cae en lugar de registrar un error.
  - Al workflow le falta el Webhook y la respuesta al Webhook.
  - Al prompt le faltan dos reglas de la consigna: "si no hay información, no afirmar que algo no existe" y "elegir la categoría principal". Las dejamos para después de la primera corrida, para usarlas como la mejora de la tarea 5.
- Uso de IA: usamos Claude para revisar el diseño contra la consigna. Lo comprobamos leyendo la consigna y los archivos del inbox.
- Lo que corregimos o descartamos:
  - La IA numeró mal las consultas; lo corregimos comparando con los archivos del inbox.
  - La IA afirmó que la consigna no exigía mandar la documentación completa; la tarea 3 dice que sí, y lo corregimos.
  - La IA propuso una regla fija para la categoría principal; la descartamos. Dejamos que la elija Gemini y en las pruebas aceptamos cualquier categoría razonable.

### Sesión 5 — 13/12/2026: cerrar el sistema

- Marcos agregó a `processor.py` el control del tipo de cada campo, con su prueba (24 pruebas OK), le sumó comentarios al código y pasó sus archivos de prueba a la carpeta `pruebas/`.
- Enzo cambió el disparador manual por un Webhook (`POST /webhook/consultas`), agregó un nodo que deja solo el JSON de Gemini (Limpiar salida) y otro que devuelve la respuesta (Responder), quitó el nodo Basic LLM Chain y puso los nodos en español. El prompt quedó igual, salvo que ahora toma el id y la pregunta del Webhook.
- Felipe agregó los casos propios 013, 014 y 015, escribió los resultados esperados en `docs/pruebas.md` y sumó `pruebas/correr_pruebas.py` para correr las pruebas y anotar los resultados.
- Entre los tres completamos el diseño, el README y la presentación.
- Decisiones y motivos:
  - Cada corrida de pruebas usa su propio archivo de estado, para repetir pruebas sin borrar resultados.
  - La mejora de la tarea 5 son las dos reglas que le faltan al prompt; la línea de base se corre sin ellas para poder comparar.
  - La categoría principal la elige Gemini, y en las pruebas aceptamos cualquier categoría razonable.
- Uso de IA: Claude nos propuso y escribió buena parte de estos cambios. `pruebas/correr_pruebas.py` fue idea y diseño suyo, para correr las pruebas y anotar los resultados sin copiarlos a mano. Lo revisamos entre los tres, corrimos las pruebas automáticas y probamos el script contra un servidor que imita al workflow. El workflow real lo probamos al importarlo, con `pruebas/preguntar.py`.
- Lo que corregimos o descartamos: descartamos agregar un nodo para fijar el id, porque Python ya lo controla.
- Próximos pasos: importar y publicar el workflow, y correr las pruebas.

### Sesión 6 — 13/12/2026: línea de base

- ebprospectsuy-netizen corrió las 12 consultas públicas y los 3 casos propios contra el workflow publicado (`python pruebas/correr_pruebas.py base`).
- Coinciden con lo esperado 12 de 15. No coinciden: 007, 009, 011.
- Segunda corrida con el mismo inbox: 0 pedidos nuevos. La consulta 013 agregada después: se procesó sola.
- Detalle en `docs/pruebas.md` y respuestas completas en `pruebas/resultados/linea_de_base.json`.
- Próximos pasos: agregar al prompt las dos reglas que faltan y repetir la corrida.

### Sesión 7 — 13/12/2026: mejora del prompt

- Se agregaron al prompt las dos reglas que faltaban y ebprospectsuy-netizen repitió las 15 consultas (`python pruebas/correr_pruebas.py mejora`).
- Puntaje: 42 en la línea de base y 43 con la mejora.
- Conservamos la mejora: sumó 43 puntos contra 42 de la línea de base.
- Detalle en `docs/pruebas.md`.

### Sesión 8 — 13/12/2026: comprobaciones técnicas

- ebprospectsuy-netizen corrió las comprobaciones técnicas (`python pruebas/correr_pruebas.py tecnicas`): consulta vacía, contrato incumplido, estado dañado, n8n inaccesible y recuperación, y las pruebas automáticas.
- Coinciden con lo esperado 6 de 6. Detalle en `docs/pruebas.md`.

### Sesión 9 — 13/12/2026: línea de base

- ebprospectsuy-netizen corrió las 12 consultas públicas y los 3 casos propios contra el workflow publicado (`python pruebas/correr_pruebas.py base`).
- Coinciden con lo esperado 13 de 15. No coinciden: 009, 011.
- Segunda corrida con el mismo inbox: 0 pedidos nuevos. La consulta 013 agregada después: se procesó sola.
- Detalle en `docs/pruebas.md` y respuestas completas en `pruebas/resultados/linea_de_base.json`.
- Próximos pasos: agregar al prompt las dos reglas que faltan y repetir la corrida.

### Sesión 10 — 13/12/2026: mejora del prompt

- Se agregaron al prompt las dos reglas que faltaban y ebprospectsuy-netizen repitió las 15 consultas (`python pruebas/correr_pruebas.py mejora`).
- Puntaje: 43 en la línea de base y 37 con la mejora.
- Descartamos la mejora: sumó 37 puntos contra 43 de la línea de base. Volvimos al prompt anterior.
- Detalle en `docs/pruebas.md`.

### Sesión 11 — 13/12/2026: comprobaciones técnicas

- ebprospectsuy-netizen corrió las comprobaciones técnicas (`python pruebas/correr_pruebas.py tecnicas`): consulta vacía, contrato incumplido, estado dañado, n8n inaccesible y recuperación, y las pruebas automáticas.
- Coinciden con lo esperado 6 de 6. Detalle en `docs/pruebas.md`.

## Contribuciones

- **Marcos:** entorno (tarea 1), `processor.py` y su validación, servidor falso, pruebas automáticas, `preguntar.py` y la primera bitácora.
- **Enzo:** credencial de Gemini, el workflow (primera versión y versión final con Webhook), el prompt, `recursos/ia_responsable.md` y la integración del PR #1.
- **Felipe:** análisis y diseño, revisión del procesador y del workflow, casos de prueba con sus resultados esperados y organización de las pruebas.
- **Los tres:** README, presentación y demo.
