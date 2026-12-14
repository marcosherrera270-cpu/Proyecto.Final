# Presentación — Sistema de gestión de consultas

8 minutos de presentación y 2 de preguntas. Hablan los tres.

Diapositivas: [presentacion.pdf](presentacion.pdf)

## Guion

| Tiempo | Quién | Qué se muestra |
|---|---|---|
| 0:00–1:00 | Felipe | **El problema:** el Centro recibe consultas y hay que distinguir cuáles se responden con su documentación y cuáles necesitan a una persona. |
| 1:00–2:30 | Felipe | **El diseño:** el diagrama del recorrido, qué hace cada parte y la tabla de los cuatro casos (`docs/diseno.md`). |
| 2:30–4:00 | Marcos | **Python:** cómo guarda el estado, cómo valida la respuesta y por qué un fallo es `error` y no una derivación. |
| 4:00–5:30 | Enzo | **n8n y el prompt:** el workflow en pantalla y las reglas del prompt. |
| 5:30–7:00 | Marcos | **Demo** (abajo). |
| 7:00–8:00 | Felipe | **Pruebas:** qué funcionó, qué falló, la mejora antes y después, y las limitaciones (`docs/pruebas.md`). |

## Demo (menos de dos minutos)

**Antes de presentar:** n8n prendido y el workflow publicado. La demo usa la carpeta `presentacion/demo`, con la consulta 006 (se resuelve) y la 012 (se deriva), y su propio archivo de estado, así que no toca nada más.

1. **Fallo técnico:** `docker compose stop` y después `python pruebas/correr_pruebas.py demo --reset`. Las dos consultas quedan en `error`, con el motivo.
2. **Recuperación:** `docker compose up -d --wait` y después `python pruebas/correr_pruebas.py demo`. Se reintentan: la 006 queda `resolved` con su fuente y la 012 queda `needs_review` con el motivo.
3. **Persistencia:** `python pruebas/correr_pruebas.py demo` otra vez. Las dos aparecen como omitidas.

Al final, mostrar `data/state_demo.json`.
