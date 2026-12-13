# Banco de prompts

Referencia general de los pedidos más importantes que le hicimos a la IA (Claude) durante el desarrollo. No es un registro de cada prompt. El prompt que usa el sistema con Gemini está dentro de `workflow.json`.

| Para qué | Qué le pedimos (resumen) | Cómo lo comprobamos |
|---|---|---|
| Entender la consigna | Analizar la consigna, la especificación y la rúbrica, y decir qué le toca a Python, a n8n y a Gemini | Lo comparamos con la consigna y la especificación |
| Diseño | Proponer cómo tratar los cuatro casos de la política y dibujar el recorrido de una consulta | Lo comparamos con la especificación y la documentación del Centro |
| Probar el procesador | Armar un servidor falso para probar sin n8n, y pruebas automáticas para la validación y el estado | Corrimos todo antes de aceptarlo |
| Revisión | Revisar el diseño, el procesador y el workflow contra la consigna, y decir qué faltaba | Lo verificamos con los archivos del inbox y la consigna; corregimos dos errores de la IA (bitácora, sesión 4) |
| Completar el sistema | Agregar el Webhook y la respuesta al workflow, y el control de tipos al procesador | Pruebas automáticas y prueba del workflow con `pruebas/preguntar.py` |
| Automatizar las pruebas | Como la IA no podía correr las pruebas, le pedimos una forma de correrlas y anotar los resultados sin copiarlos a mano. Propuso y diseñó `pruebas/correr_pruebas.py` | Lo revisamos y lo probamos contra un servidor que imita al workflow |
| Documentación | Pasar la bitácora y el diseño a un lenguaje simple y corto, como lo venimos escribiendo | Lo leímos y ajustamos entre los tres |
