# Presentación y demo

8 minutos de presentación y 2 de preguntas. Hablan los tres.

Diapositivas: [presentacion.pdf](presentacion.pdf). En las notas de cada una dice quién habla.

## Guion

| Tiempo | Quién | Diapositivas | Qué se cuenta |
|---|---|---|---|
| 0:00–1:00 | Felipe | 1–2 | El problema: qué consultas se responden con la documentación y cuáles necesitan a una persona. |
| 1:00–2:30 | Felipe | 3–5 | El recorrido de una consulta; cuándo se responde, se deriva o queda en error; las decisiones principales. |
| 2:30–4:00 | Marcos | 6 | Python: cómo guarda el estado y cómo valida la respuesta. |
| 4:00–5:30 | Enzo | 7 | n8n y el prompt, con el workflow abierto en pantalla. |
| 5:30–7:00 | Marcos | 8 | La demo (abajo). |
| 7:00–7:30 | Enzo | 9 | Resultados de las pruebas. |
| 7:30–8:00 | Felipe | 10 | La mejora y los límites. |
| 8:00–10:00 | Los tres | 11 | Preguntas. |

## Demo

Se corre con el programa real, `processor.py`, sobre una carpeta aparte con dos consultas: la 006, que se responde, y la 012, que se deriva. Así no se toca el inbox ni `data/state.json`.

### Antes de presentar

Con n8n prendido y el workflow publicado, apuntar el programa a la carpeta de la demo y empezar de cero:

```text
copy presentacion\config_demo.json config.json
del data\state_demo.json
```

Si `data\state_demo.json` no existe, `del` avisa y no pasa nada.

### En la defensa

| Paso | Comandos | Qué se ve |
|---|---|---|
| 1. Fallo técnico | `docker compose stop` y `python processor.py` | Las dos consultas quedan en `error`, con el motivo. |
| 2. Recuperación | `docker compose up -d --wait` y `python processor.py` | Se reintentan: la 006 queda `resolved` con su fuente y la 012 `needs_review` con el motivo. |
| 3. Persistencia | `python processor.py` | Las dos aparecen como omitidas. |

Al final, abrir `data/state_demo.json`.

Si en la recuperación la 006 da error HTTP 500, correr `python processor.py` otra vez: eso mismo muestra el reintento.

### Después

Volver a la configuración normal:

```text
copy config.example.json config.json
```
