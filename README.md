# Sistema de gestión de consultas — Centro Horizonte

Proyecto integrador. **Equipo:** Marcos Herrera, Enzo Bartolic y Felipe Rezende.

## Qué hace

Lee consultas desde archivos de texto (`inbox/`) y decide si se pueden **responder con la documentación del Centro** (`knowledge/knowledge_base.md`) o si hay que **derivarlas a una persona**:

- **Python** (`processor.py`) lee cada consulta, la manda a n8n, revisa la respuesta y guarda el resultado en `data/state.json`.
- **n8n** (`workflow.json`) lee la documentación completa y le pregunta a Gemini.
- **Gemini** clasifica la consulta y responde o deriva.

Las consultas ya resueltas o derivadas no se vuelven a mandar. Las que quedan en error se reintentan en la próxima ejecución. Más detalle en [docs/diseno.md](docs/diseno.md).

## Requisitos

- Docker con Compose v2.
- Python 3.11 o posterior.
- Una clave gratuita de Gemini API ([Google AI Studio](https://aistudio.google.com/apikey)).

## Puesta en marcha

1. Levantar n8n desde la carpeta del proyecto:

   ```text
   docker compose up -d --wait
   ```

2. Entrar a http://localhost:5678, crear la cuenta local y agregar una credencial de **Google Gemini** con la clave.
3. Importar `workflow.json` (Import from File), elegir la credencial en el nodo de Gemini y **publicar** el workflow.
4. Crear la configuración local, que no se sube al repositorio:

   ```text
   copy config.example.json config.json
   ```

   (En Linux o macOS: `cp config.example.json config.json`.)

5. Probar una pregunta suelta:

   ```text
   python pruebas/preguntar.py "¿Cómo puedo contactar al área administrativa?"
   ```

   Tiene que terminar con `VÁLIDO: cumple el contrato`.

## Ejecutar

```text
python processor.py
```

Procesa las consultas pendientes de `inbox/` y muestra un resumen. Si se corre de nuevo, omite las terminadas.

Para detener n8n: `docker compose stop`. **No usar `docker compose down -v`**, porque borra la cuenta, la credencial y el workflow.

## Pruebas

Con n8n prendido y el workflow publicado:

```text
python pruebas/correr_pruebas.py base
python pruebas/correr_pruebas.py mejora
python pruebas/correr_pruebas.py tecnicas
```

- `base` corre las 12 consultas públicas y los 3 casos propios, repite la corrida para comprobar que no se reprocesan, y agrega la `consulta_013` aparte. Es la línea de base: se corre **sin** las dos reglas de la mejora que figuran en [docs/pruebas.md](docs/pruebas.md). Como `workflow.json` ya las trae, antes hay que borrarlas del prompt (nodo Consultar a Gemini) y publicar.
- `mejora` se corre después de volver a poner esas dos reglas y publicar. Repite las consultas y compara con la línea de base.
- `tecnicas` prueba la consulta vacía, una respuesta fuera de contrato (con el servidor falso `pruebas/mock_webhook.py`), un archivo de estado dañado, n8n inaccesible y la recuperación, y corre las pruebas automáticas.

Cada corrida usa su propio archivo de estado en `data/`, así no se pisa nada. Los resultados se anotan solos en [docs/pruebas.md](docs/pruebas.md), reemplazando los anteriores, y en la bitácora.

Las pruebas automáticas también se pueden correr solas, sin n8n: `python -m unittest discover -s pruebas -v`.

Todo lo de pruebas está en la carpeta `pruebas/`: los programas, la evidencia de las pruebas automáticas y, en `pruebas/resultados/`, las respuestas completas de cada corrida.

## Limitaciones

- Gemini puede responder distinto ante la misma consulta.
- La cuota gratuita de Gemini puede cortar una corrida. Esas consultas quedan en error y se reintentan.
- Python valida el formato de la respuesta, pero no puede comprobar que lo que dice esté en la documentación. Eso lo revisamos en las pruebas.
- Todos los datos son inventados. Con datos reales habría que proteger los datos personales de quien consulta.

## Documentación

- [Diseño](docs/diseno.md)
- [Bitácora](docs/bitacora.md)
- [Pruebas](docs/pruebas.md)
- [Prompts usados con IA](docs/prompts.md)
- [Presentación y demo](presentacion/README.md)
