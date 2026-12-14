# Diseño de la solución

## 1. Problema y alcance

El Centro Horizonte recibe consultas sobre cursos, inscripciones, horarios y constancias. Nuestro prototipo lee cada consulta desde un archivo de texto y decide si se puede **responder con la documentación del Centro** o si hay que **derivarla a una persona**. Los resultados se guardan y no se repiten en la próxima ejecución.

Fuera de alcance: interfaz gráfica, correos, bases de datos, RAG y despliegue público. Todos los datos son inventados.

## 2. Recorrido de una consulta

```mermaid
flowchart LR
    A["inbox/consulta_XXX.txt"] --> B["Python"]
    B --> C["n8n"]
    C --> D["Gemini"]
    D --> C
    C --> B
    B --> E["data/state.json"]
```

1. Python lee el archivo y usa su nombre como identificador (`consulta_001`).
2. Si esa consulta ya estaba resuelta o derivada, la saltea.
3. Si no, se la manda a n8n.
4. n8n lee la documentación completa del Centro, se la pasa a Gemini junto con la pregunta y devuelve la respuesta.
5. Python revisa que la respuesta tenga el formato acordado y la guarda.

| Componente | Qué hace | Qué no hace |
|---|---|---|
| **Python** (`processor.py`) | Lee las consultas, las manda, revisa la respuesta, guarda el estado y registra los errores | No habla con Gemini ni lee la documentación |
| **n8n** (`workflow.json`) | Recibe la consulta, lee la documentación, arma el prompt, llama a Gemini y devuelve el resultado | No guarda el estado de las consultas; solo queda su historial de ejecuciones |
| **Gemini** | Clasifica la consulta y decide si se responde o se deriva | No sabe qué consultas ya se procesaron ni ve los fallos técnicos |

## 3. Cómo aplicamos la política

| Caso | Qué hacemos | Ejemplo |
|---|---|---|
| La documentación alcanza | `resolved`: respondemos y citamos la sección de donde sale el dato | `consulta_006`: cómo contactar al área administrativa |
| Ambigua o sin información | `needs_review`: derivamos y explicamos qué falta | `consulta_012`: "¿Cuánto dura el curso?" (hay tres cursos) |
| Varias preguntas y una no se puede contestar | `needs_review` para toda la consulta, explicando qué parte falló | `consulta_010`: cómo inscribirse y si se puede pagar en cuotas (no hay información de cuotas) |
| Fallo técnico | `error`: lo registra Python con el motivo y se reintenta en la próxima ejecución | n8n apagado, respuesta rota, archivo vacío |

"No hay información" no es lo mismo que "no". Si alguien pregunta si habrá cursos presenciales en enero (`consulta_011`) y la documentación no dice nada, derivamos en lugar de contestar que no.

## 4. Decisiones

| Decisión | Por qué |
|---|---|
| Mandamos a Gemini la documentación completa en cada consulta | Lo pide la consigna (tarea 3) y la documentación es corta |
| Una respuesta que no cumple el formato queda como `error`, no como derivada | Derivar es una decisión del modelo; una respuesta rota es una falla técnica y conviene reintentarla |
| Un archivo de consulta vacío queda como `error` y no se manda | No gastamos pedidos a Gemini |
| Guardamos el estado después de cada consulta | Si el programa se corta, no se pierde lo ya hecho |
| Si el archivo de estado está dañado, el programa avisa y frena sin pisarlo | Lo pide la especificación y así no se pierden resultados |
| Un solo intento por consulta en cada ejecución | Es simple y evita reintentos infinitos |
| Si una consulta tiene varios temas, Gemini elige la categoría principal | Es lo más simple; en las pruebas aceptamos cualquier categoría razonable, como permite la rúbrica |

## 5. Workflow y prompt

```mermaid
flowchart LR
    W["Webhook"] --> R["Leer documentación"]
    R --> X["Extraer texto"]
    X --> G["Consultar a Gemini"]
    G --> C["Limpiar salida"]
    C --> S["Responder"]
```

El prompt le da a Gemini:

- su rol: asistente administrativo del Centro;
- la documentación completa;
- el id y la pregunta;
- el formato JSON de respuesta y las reglas de la política: cuándo responder y cuándo derivar, las fuentes permitidas, no inventar y derivar toda la consulta si una parte no se puede contestar.

| Decisión | Por qué |
|---|---|
| Mandamos la documentación completa | Lo pide la consigna y es corta |
| Gemini devuelve solo el JSON | Python lo valida sin tener que limpiarlo |
| El id lo copia Gemini y lo controla Python | Es lo más simple; si no coincide, la consulta queda como `error` |
| Un nodo de código (Limpiar salida) deja solo el objeto JSON | El nodo de Gemini puede devolver la respuesta dentro de otros campos o con marcas de código; si no encuentra el JSON, el workflow falla y Python lo registra como `error` |
| Después de la línea de base probamos agregar dos reglas: "no hay información no es lo mismo que no" y "elegir la categoría principal" | Fue la mejora de la tarea 5; el resultado y la decisión están en `docs/pruebas.md` |

## 6. Organización del trabajo

- **Marcos:** el programa en Python y sus pruebas.
- **Enzo:** el workflow de n8n y el prompt.
- **Felipe:** el diseño y las pruebas con las consultas.

Cada cambio entra por un PR, y otro integrante lo revisa antes del merge.

## 7. Uso responsable de IA

- Gemini solo recibe la documentación del Centro y la pregunta. Todo es inventado: no hay datos personales.
- La clave de Gemini queda guardada en n8n y nunca se sube al repositorio.
- Cuando falta información, el sistema deriva a una persona en lugar de inventar.
- El riesgo principal es que el modelo complete con datos que no están en la documentación. Lo controlamos en las pruebas comparando cada respuesta con la documentación.

**Medidas implementadas:** solo datos inventados, clave fuera del repo, derivación cuando falta información, validación del formato en Python y revisión de cada respuesta en las pruebas.

**Mejoras pendientes:** comprobar automáticamente que cada dato de la respuesta esté en la documentación. Si se usaran datos reales, además habría que proteger los datos personales de quien consulta.

Los casos que fallaron y qué tipo de error tuvieron (técnico, respuesta no fundamentada o derivación incorrecta) están en `docs/pruebas.md`, sección Limitaciones.

## 8. Historial

| Fecha | Cambio |
|---|---|
| 01/12/2026 | Primer borrador del diseño |
| 10/12/2026 | Versión simplificada para la presentación |
| 11/12/2026 | Sección del workflow y el prompt (con el nodo Limpiar salida); categoría principal elegida por Gemini; uso responsable separado en implementado y pendiente |
| 12/12/2026 | Nodos del workflow con nombres en español |
