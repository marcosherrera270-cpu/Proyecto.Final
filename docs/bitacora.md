# Bitácora del equipo

## Integrantes y acuerdos

Indiquen integrantes, responsabilidades iniciales y cómo revisarán el trabajo entre pares.

## Registro de trabajo

Repitan una entrada por sesión relevante.

* Fecha y participantes:
* Propósito de la sesión:
* Cambios realizados y evidencia asociada:
* Decisiones y motivos:
* Dificultades y cómo se investigaron:
* Uso de IA o ayuda externa y cómo se verificó:
* Material generado que se corrigió o descartó y motivo:
* Próximos pasos y responsables:





\# Bitácora del equipo



\## Integrantes y acuerdos



\- Integrantes: \[Marcos Herrera], \[Enzo Bartolic], \[Felipe Rezende]

\- Responsabilidades iniciales:

&#x20; - \[Marcos Herrera]: \[]

&#x20; - \[Enzo Bartolic]: \[]

&#x20; - \[Felipe Rezende]: \[]

\- Revisión entre pares: \[por ejemplo, cada cambio lo revisa otra persona antes de integrarlo]



\## Registro de trabajo



\### Sesión 1: preparación del entorno



\- Fecha y participantes: 01/12/2026, \[Enzo Bartolic,Felipe Rezende,Marcos Herrera]

\- Propósito de la sesión: preparar y verificar el entorno de trabajo.

\- Cambios realizados y evidencia asociada:

&#x20; - Se extrajo el starter y se levantó n8n con `docker compose up -d --wait`.

&#x20; - `docker compose ps` muestra el servicio n8n como \[healthy / otro estado].

&#x20; - Se accedió a n8n en http://localhost:5678 y se creó la cuenta local.

&#x20; - Se creó la credencial de Gemini en n8n y \[la prueba de conexión funcionó / falló: detalle].

&#x20; - Versión de n8n verificada con `docker compose exec n8n n8n --version`: \[resultado].

&#x20; - Base documental montada, verificada con `ls -l /files/knowledge/knowledge\\\_base.md`: \[resultado].

\- Decisiones y motivos: se usa el Compose del starter sin modificarlo, tal como pide la consigna.

\- Dificultades y cómo se investigaron:

&#x20; - `docker compose ps` devolvió "no configuration file provided: not found". La terminal estaba en `C:\\\\Users\\\\marco` y no en la carpeta con `compose.yaml`.

&#x20; - El ZIP se extrajo con una carpeta dentro de otra (`utec\\\_integrador\\\_starter\\\_v0.3.0\\\\utec\\\_integrador\\\_starter`). Se localizó la carpeta correcta con `Get-ChildItem -Recurse -Filter compose.yaml` y se usó `cd` hacia ella.

\- Uso de IA o ayuda externa y cómo se verificó:

&#x20; - Se usó Claude para orientarse con los pasos del entorno y diagnosticar el error de ruta.

&#x20; - Los comandos se ejecutaron y se comprobaron con la salida real de la terminal y con la guía de inicio del starter.

\- Material generado que se corrigió o descartó y motivo: \[anotar si aplica; por ejemplo, un esqueleto de procesador que no coincidía con la especificación técnica y hubo que ajustar].

\- Próximos pasos y responsables:

&#x20; - Completar `docs/diseno.md` (Tarea 0). Responsable: \[nombre].

&#x20; - Clasificar a mano las 12 consultas de `inbox/`. Responsable: \[nombre].

\-Se subió el starter con la bitácora y el diseño inicial a marcosherrera270-cpu/Proyecto.Final.

\-Hubo un rechazo en el push porque el repositorio ya tenía contenido, y se resolvió con git pull --no-rebase --allow-unrelated-histories.

\-No se subió el procesador.py inicial porque no coincidía con la especificación.

\## 08/12/2026 – Entorno, procesador Python y pruebas



\### Qué se hizo

\- Se levantó n8n 2.46.5 con Docker Compose y se verificó la versión.

\- Se comprobó que la base documental está montada en

&#x20; `/files/knowledge/knowledge\_base.md`.

\- Se ejecutó `processor.py` contra n8n sin workflow: las 12 consultas

&#x20; quedaron en `error` con HTTP 404. Es lo esperado, porque todavía no hay

&#x20; workflow publicado.

\- Se probó el procesador de forma aislada con un webhook falso

&#x20; (`mock\_webhook.py`, puerto 5680) y 9 consultas de prueba.

\- Se escribieron 23 pruebas unitarias (`test\_processor.py`) sobre

&#x20; `validate\_response`, `load\_state` y `save\_state`.

\- Se subió el proyecto a GitHub y se verificó desde una copia limpia.



\### Resultados (esperado vs. obtenido)

| Prueba | Esperado | Obtenido |

|---|---|---|

| Consulta válida resolved / needs\_review | se guarda el estado | OK |

| HTTP 500, JSON inválido, ID distinto, campos faltantes, fuente inválida, resolved sin fuente, archivo vacío | `error` con motivo | OK (7 casos) |

| Segunda ejecución | omite resolved y needs\_review | 14 omitidas |

| Reintento de errores | `prueba\_500` pasa a resolved | OK |

| Estado corrupto | error visible, archivo sin sobrescribir | OK |

| Pruebas unitarias | 23 OK | 23 OK |

| Copia limpia desde GitHub | pruebas OK y arranque con 404 | OK |



Evidencia: `docs/evidencia\_unittest.txt`.



\### Dificultades y cómo se resolvieron

\- \*\*Pegado en la terminal:\*\* se pegaron bloques de JSON y salidas completas

&#x20; en PowerShell y se ejecutaron como comandos. Se aclaró que solo se

&#x20; pegan comandos, sin el prompt ni la salida.

\- \*\*Archivo reemplazado por error:\*\* un commit (`656368b`) dejó

&#x20; `processor.py` con el contenido de `test\_processor.py` (3821 bytes en

&#x20; lugar de 6091). Se detectó al comparar tamaños en la copia limpia, se

&#x20; confirmó con `git diff` y se restauró desde el commit `80a6a81`

&#x20; (`git checkout 80a6a81 -- processor.py`). Después se repitieron las 23

&#x20; pruebas.

\- \*\*Push rechazado:\*\* el remoto tenía commits nuevos. Se resolvió con

&#x20; `git pull --rebase` en lugar de forzar el push.

\- \*\*Paginador de Git:\*\* `less` no está instalado; se usa

&#x20; `git --no-pager`.



\### Uso de IA

Se usó Claude para generar el mock, las pruebas unitarias y los comandos de

verificación. Todo se ejecutó y se contrastó con los resultados esperados

antes de aceptarlo. La IA también ayudó a diagnosticar el archivo

reemplazado, y el diagnóstico se confirmó con `git diff` y con el tamaño

del archivo.



\### Próximos pasos

1\. Crear la credencial de Gemini en n8n.

2\. Construir y publicar el workflow (Webhook, lectura de la base, Gemini,

&#x20;  validación y respuesta).

3\. Ejecutar los 12 casos públicos y 3 adicionales, y compararlos con los

&#x20;  esperados.

4\. Exportar `workflow.json` y actualizar el README.

\### Prueba de una pregunta suelta

Se creó `preguntar.py` para enviar una pregunta al webhook y validar la

respuesta con `validate\_response`. Se probó contra el mock (puerto 5680) y

devolvió `resolved` con `VALIDO: cumple el contrato`. Falta repetirlo con

el workflow real de n8n y Gemini.

\### Prueba con n8n sin workflow

Con n8n encendido y sin workflow publicado, `preguntar.py` devuelve

`ERROR: El Webhook devolvió HTTP 404`. Es lo esperado: el procesador y el

script llegan a n8n, pero todavía no existe el webhook `/webhook/consultas`.

Se repetirá la misma pregunta cuando el workflow esté publicado.

