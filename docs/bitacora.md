# Bitácora del equipo

## Integrantes y acuerdos

- Integrantes: Marcos Herrera, Enzo Bartolic, Felipe Rezende.
- Responsabilidades iniciales:
  - Marcos Herrera: procesador Python y pruebas.
  - Enzo Bartolic: workflow de n8n.
  - Felipe Rezende: [completar].
- Revisión entre pares: [completar; por ejemplo, cada cambio lo revisa otra persona antes de subirlo a GitHub].

## Registro de trabajo

### Sesión 1: preparación del entorno

- Fecha y participantes: 01/12/2026. Enzo Bartolic, Felipe Rezende, Marcos Herrera. [Verificar la fecha.]
- Propósito de la sesión: preparar y verificar el entorno de trabajo.
- Cambios realizados y evidencia asociada:
  - Se extrajo el starter y se levantó n8n con `docker compose up -d --wait`.
  - Se accedió a n8n en http://localhost:5678 y se creó la cuenta local.
  - Se subió el starter con la bitácora y el diseño inicial a `marcosherrera270-cpu/Proyecto.Final`.
  - [Completar: estado de `docker compose ps` y resultado de la credencial de Gemini.]
- Decisiones y motivos: se usa el Compose del starter sin modificarlo, tal como pide la consigna.
- Dificultades y cómo se investigaron:
  - `docker compose ps` devolvió "no configuration file provided: not found". La terminal estaba en `C:\Users\marco` y no en la carpeta con `compose.yaml`.
  - El ZIP se extrajo con una carpeta dentro de otra (`utec_integrador_starter_v0.3.0\utec_integrador_starter`). Se localizó la carpeta correcta con `Get-ChildItem -Recurse -Filter compose.yaml` y se usó `cd`.
  - El primer push fue rechazado porque el repositorio ya tenía contenido. Se resolvió con `git pull --no-rebase --allow-unrelated-histories`.
- Uso de IA o ayuda externa y cómo se verificó: se usó Claude para orientarse con los pasos del entorno y diagnosticar el error de ruta. Los comandos se ejecutaron y se compararon con la salida real y con la guía de inicio.
- Material generado que se corrigió o descartó y motivo: en esta sesión no se subió el `processor.py` inicial porque no coincidía con la especificación técnica.
- Próximos pasos y responsables:
  - Completar `docs/diseno.md`. Responsable: [completar].
  - Clasificar a mano las 12 consultas de `inbox/`. Responsable: [completar].

### Sesión 2: procesador Python y pruebas

- Fecha y participantes: 08/12/2026. Marcos Herrera. [Agregar a quien haya participado.]
- Propósito de la sesión: verificar el entorno, probar el procesador Python de forma aislada y subir el trabajo a GitHub.
- Cambios realizados y evidencia asociada:
  - Se verificó n8n 2.46.5 con `docker compose exec n8n n8n --version` y la base documental montada en `/files/knowledge/knowledge_base.md` (3020 bytes).
  - Se ejecutó `processor.py` contra n8n sin workflow: las 12 consultas quedaron en `error` con HTTP 404, lo esperado porque todavía no hay workflow publicado.
  - Se probó el procesador con un webhook falso (`mock_webhook.py`, puerto 5680) y 9 consultas de prueba.
  - Se escribieron 23 pruebas unitarias (`test_processor.py`) sobre `validate_response`, `load_state` y `save_state`. Evidencia: `docs/evidencia_unittest.txt`.
  - Se creó `preguntar.py` para enviar una pregunta suelta al webhook y validar la respuesta con `validate_response`. Contra el mock devolvió `resolved` con `VALIDO: cumple el contrato`. Contra n8n sin workflow devolvió `ERROR: El Webhook devolvió HTTP 404`.
  - Se verificó el proyecto desde una copia limpia clonada de GitHub: 23 pruebas OK y arranque con 404.
- Resultados (esperado vs. obtenido):

| Prueba | Esperado | Obtenido |
|---|---|---|
| Consultas válidas resolved y needs_review | se guarda el estado | OK |
| HTTP 500, JSON inválido, ID distinto, campos faltantes, fuente inválida, resolved sin fuente, archivo vacío | `error` con motivo | OK (7 casos) |
| Segunda ejecución | omite resolved y needs_review | 14 omitidas |
| Reintento de errores | `prueba_500` pasa a resolved | OK |
| Estado corrupto | error visible, archivo sin sobrescribir | OK |
| Pruebas unitarias | 23 OK | 23 OK |
| Copia limpia desde GitHub | pruebas OK y arranque con 404 | OK |

- Decisiones y motivos:
  - Probar el procesador con un mock antes de tener el workflow, para aislar los fallos de Python de los de n8n y Gemini.
  - Resolver el push rechazado con `git pull --rebase` y no con `--force`, para no perder los commits del remoto.
- Dificultades y cómo se investigaron:
  - Se pegaron bloques de código y salidas completas en PowerShell y se ejecutaron como comandos. Desde entonces solo se pegan los comandos, sin el prompt ni la salida.
  - Un commit (`656368b`) dejó `processor.py` con el contenido de `test_processor.py` (3821 bytes en lugar de 6091). Se detectó al comparar tamaños en la copia limpia, se confirmó con `git diff` y se restauró desde `80a6a81` con `git checkout 80a6a81 -- processor.py`. Después se repitieron las 23 pruebas.
  - `git log` falló porque `less` no está instalado. Se usa `git --no-pager`.
- Uso de IA o ayuda externa y cómo se verificó: se usó Claude para generar el mock, las pruebas, `preguntar.py` y los comandos de verificación. Todo se ejecutó y se contrastó con los resultados esperados antes de aceptarlo. El diagnóstico del archivo reemplazado se confirmó con `git diff` y con el tamaño del archivo.
- Material generado que se corrigió o descartó y motivo: la primera versión de `mock_webhook.py` se pegó cortada (error de sintaxis en la línea 33). Se reemplazó por una versión más compacta y se verificó con `py_compile`.
- Próximos pasos y responsables:
  - Crear la credencial de Gemini y construir el workflow de n8n. Responsable: [completar; Enzo Bartolic según el reparto inicial].
  - Publicar el workflow y repetir la prueba de `preguntar.py`.
  - Ejecutar los 12 casos públicos y 3 adicionales, con esperados definidos antes de correr.
  - Exportar `workflow.json`, completar `docs/diseno.md` y actualizar el README.
