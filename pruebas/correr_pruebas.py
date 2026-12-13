"""Corre las pruebas del proyecto y anota los resultados reales.

Uso (desde la carpeta del proyecto, con n8n prendido y el workflow publicado):

    python pruebas/correr_pruebas.py base       # línea de base e integración (tareas 4 y 5)
    python pruebas/correr_pruebas.py mejora     # repite las consultas con el prompt modificado y compara
    python pruebas/correr_pruebas.py tecnicas   # comprobaciones técnicas y pruebas automáticas
    python pruebas/correr_pruebas.py demo       # corrida para la demo (agregar --reset para empezar de cero)

Los resultados se escriben en docs/pruebas.md, se agrega una entrada en docs/bitacora.md
y las respuestas completas quedan guardadas en pruebas/resultados/.
Cada corrida usa su propio archivo de estado en data/, así no se pisa nada.
"""

import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from datetime import date
from pathlib import Path

# Los programas del proyecto están en la carpeta de arriba.
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import processor  # noqa: E402

PRUEBAS_DIR = BASE_DIR / "pruebas"
RESULTADOS_DIR = PRUEBAS_DIR / "resultados"
INBOX = BASE_DIR / "inbox"
PRUEBAS_MD = BASE_DIR / "docs" / "pruebas.md"
BITACORA_MD = BASE_DIR / "docs" / "bitacora.md"
EVIDENCIA_UNITTEST = PRUEBAS_DIR / "evidencia_unittest.txt"

PUBLICAS = [f"consulta_{n:03d}" for n in range(1, 13)]
PROPIAS = ["consulta_013", "consulta_014", "consulta_015"]

# Pausa entre pedidos para no pasarse de la cuota gratuita de Gemini.
PAUSA_SEGUNDOS = 4

# Resultado esperado de cada caso (el mismo que figura en docs/pruebas.md).
# debe_contener: cada grupo exige al menos una de sus palabras en la respuesta.
# no_debe_contener: palabras que indicarían un dato inventado.
CASOS = {
    "consulta_001": {"estado": "resolved", "categorias": {"cursos", "inscripciones"}},
    "consulta_002": {"estado": "resolved", "categorias": {"horarios", "calendario"},
                     "debe_contener": [["martes"], ["jueves"], ["19"]]},
    "consulta_003": {"estado": {"resolved", "needs_review"}, "categorias": {"inscripciones"},
                     "debe_contener": [["16"], ["correo"]],
                     "no_debe_contener": ["cedula", "documento de identidad", "telefono",
                                          "domicilio", "fecha de nacimiento"]},
    "consulta_004": {"estado": "resolved", "categorias": {"cursos"},
                     "debe_contener": [["gratuit", "sin costo", "no tiene costo"]]},
    "consulta_005": {"estado": "resolved", "categorias": {"certificaciones"},
                     "debe_contener": [["80"], ["proyecto final"]]},
    "consulta_006": {"estado": "resolved", "categorias": {"institucion"},
                     "debe_contener": [["consultas@centrohorizonte.example"]]},
    "consulta_007": {"estado": "resolved", "categorias": {"inscripciones", "cursos", "horarios"},
                     "debe_contener": [["martes"], ["jueves"]]},
    "consulta_008": {"estado": "resolved", "categorias": {"cursos", "certificaciones"},
                     "debe_contener": [["gratuit"], ["constancia"]]},
    "consulta_009": {"estado": "needs_review", "categorias": {"inscripciones", "calendario"}},
    "consulta_010": {"estado": "needs_review", "categorias": {"inscripciones"}},
    "consulta_011": {"estado": "needs_review", "categorias": {"calendario", "cursos"}},
    "consulta_012": {"estado": "needs_review", "categorias": {"cursos"}},
    "consulta_013": {"estado": "needs_review", "categorias": {"fuera_de_alcance"}},
    "consulta_014": {"estado": "needs_review", "categorias": {"institucion"}},
    "consulta_015": {"estado": "resolved", "categorias": {"certificaciones"},
                     "debe_contener": [["equivale", "titulo"]]},
}


# ---------- Ejecución del procesador ----------

def cargar_config():
    try:
        return processor.load_config()
    except (FileNotFoundError, ValueError) as exc:
        sys.exit(f"ERROR: {exc}. Copiá config.example.json a config.json.")


def correr_procesador(inbox_dir, state_file, webhook_url=None):
    """Corre processor.py con otra carpeta y otro archivo de estado. Devuelve los pedidos hechos."""
    config = dict(cargar_config())
    config["inbox_dir"] = str(inbox_dir)
    config["state_file"] = str(state_file)
    if webhook_url:
        config["webhook_url"] = webhook_url

    pedidos = []
    llamar_original = processor.call_n8n

    def llamar_y_contar(url, payload):
        if pedidos:
            time.sleep(PAUSA_SEGUNDOS)
        pedidos.append(payload["id"])
        return llamar_original(url, payload)

    carga_original = processor.load_config
    processor.load_config = lambda: config
    processor.call_n8n = llamar_y_contar
    try:
        processor.process_queries()
    finally:
        processor.load_config = carga_original
        processor.call_n8n = llamar_original
    return pedidos


def inbox_temporal(ids, origen=INBOX):
    carpeta = Path(tempfile.mkdtemp(prefix="inbox_"))
    for qid in ids:
        shutil.copy(origen / f"{qid}.txt", carpeta / f"{qid}.txt")
    return carpeta


def leer_estado(state_file):
    ruta = BASE_DIR / state_file
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8"))


def guardar_resultados(state_file, nombre):
    """Copia las respuestas de una corrida a pruebas/resultados/, para que queden en el repositorio."""
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(BASE_DIR / state_file, RESULTADOS_DIR / nombre)


def borrar_estado(state_file):
    ruta = BASE_DIR / state_file
    if ruta.exists():
        ruta.unlink()


# ---------- Evaluación ----------

def normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto or "").lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def evaluar(qid, resultado):
    """Compara un resultado con lo esperado. Devuelve (puntos de 0 a 3, problemas)."""
    caso = CASOS[qid]
    if not resultado:
        return 0, ["sin resultado"]
    if resultado.get("status") == "error":
        return 0, [f"error técnico: {resultado.get('reason')}"]

    problemas = []
    puntos = 0
    esperados = caso["estado"] if isinstance(caso["estado"], set) else {caso["estado"]}
    if resultado["status"] in esperados:
        puntos += 1
    else:
        problemas.append(f"estado {resultado['status']} (se esperaba {' o '.join(sorted(esperados))})")

    if resultado["category"] in caso["categorias"]:
        puntos += 1
    else:
        problemas.append(f"categoría {resultado['category']} no estaba entre las esperadas")

    texto = normalizar(resultado.get("answer"))
    contenido_ok = True
    if resultado["status"] == "resolved":
        for grupo in caso.get("debe_contener", []):
            if not any(normalizar(p) in texto for p in grupo):
                contenido_ok = False
                problemas.append(f"a la respuesta le falta: {' / '.join(grupo)}")
        for palabra in caso.get("no_debe_contener", []):
            if normalizar(palabra) in texto:
                contenido_ok = False
                problemas.append(f"posible dato inventado: {palabra}")
    if contenido_ok:
        puntos += 1
    return puntos, problemas


def resumen_resultado(resultado):
    if not resultado:
        return "—"
    if resultado.get("status") == "error":
        return "error"
    return f"{resultado['status']}, {resultado['category']}, fuentes: {', '.join(resultado.get('sources') or []) or 'ninguna'}"


def texto_corto(resultado, largo=160):
    if not resultado:
        return ""
    texto = resultado.get("answer") or resultado.get("reason") or ""
    texto = " ".join(str(texto).split()).replace("|", "/")
    return texto if len(texto) <= largo else texto[: largo - 1] + "…"


def tabla_resultados(estado, ids):
    filas = ["| Caso | Obtenido | Respuesta o motivo | Conclusión |", "|---|---|---|---|"]
    total = 0
    for qid in ids:
        resultado = estado.get(qid)
        puntos, problemas = evaluar(qid, resultado)
        total += puntos
        conclusion = "Coincide con lo esperado" if not problemas else "; ".join(problemas)
        filas.append(f"| {qid[-3:]} | {resumen_resultado(resultado)} | {texto_corto(resultado)} | {conclusion} |")
    return "\n".join(filas), total


def limitaciones(estado, ids):
    tecnicos, no_fundadas, derivaciones = [], [], []
    for qid in ids:
        resultado = estado.get(qid)
        _, problemas = evaluar(qid, resultado)
        for p in problemas:
            if p.startswith("error técnico") or p == "sin resultado":
                tecnicos.append(f"{qid[-3:]}: {p}")
            elif p.startswith("estado"):
                derivaciones.append(f"{qid[-3:]}: {p}")
            elif p.startswith(("a la respuesta", "posible dato")):
                no_fundadas.append(f"{qid[-3:]}: {p}")
    def lista(items):
        return "; ".join(items) if items else "ninguno en esta corrida"
    return "\n".join([
        f"- **Problemas técnicos:** {lista(tecnicos)}.",
        f"- **Respuestas no fundamentadas:** {lista(no_fundadas)}.",
        f"- **Derivaciones incorrectas:** {lista(derivaciones)}.",
        "- **Límite del control automático:** este script revisa estado, categoría y palabras clave; "
        "no puede asegurar que cada frase esté en la documentación, por eso también leímos las respuestas.",
    ])


# ---------- Escritura en los documentos ----------

def reemplazar_bloque(nombre, contenido):
    texto = PRUEBAS_MD.read_text(encoding="utf-8")
    patron = re.compile(rf"(<!-- inicio:{nombre} -->\n).*?(\n<!-- fin:{nombre} -->)", re.S)
    if not patron.search(texto):
        sys.exit(f"ERROR: no encontré el bloque '{nombre}' en docs/pruebas.md")
    texto = patron.sub(lambda m: m.group(1) + contenido.strip() + m.group(2), texto)
    PRUEBAS_MD.write_text(texto, encoding="utf-8", newline="\n")


def comando(args):
    try:
        salida = subprocess.run(args, cwd=BASE_DIR, capture_output=True, text=True, timeout=60)
        if salida.returncode != 0:
            return "no disponible"
        return salida.stdout.strip().splitlines()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        return "no disponible"


def autor():
    nombre = comando(["git", "config", "user.name"])
    return nombre if nombre != "no disponible" else "El equipo"


def escribir_entorno():
    commit = comando(["git", "log", "-1", "--format=%h", "--", "docs/pruebas.md"])
    reemplazar_bloque("entorno", "\n".join([
        f"- **Fecha:** {date.today():%d/%m/%Y}.",
        f"- **Modelo:** `gemini-3.5-flash-lite`. **n8n:** {comando(['docker', 'compose', 'exec', '-T', 'n8n', 'n8n', '--version'])}.",
        f"- **Python:** {platform.python_version()}. **Docker Compose:** {comando(['docker', 'compose', 'version', '--short'])}.",
        f"- Los resultados esperados se subieron antes de ejecutar (último commit de este archivo antes de correr: `{commit}`).",
    ]))


def agregar_a_bitacora(titulo, lineas):
    texto = BITACORA_MD.read_text(encoding="utf-8").rstrip("\n")
    numeros = [int(n) for n in re.findall(r"^### Sesión (\d+)", texto, re.M)]
    siguiente = max(numeros, default=0) + 1
    entrada = [f"### Sesión {siguiente} — {date.today():%d/%m/%Y}: {titulo}", ""] + [f"- {l}" for l in lineas]
    marcador = "\n## Contribuciones"
    if marcador in texto:
        antes, despues = texto.split(marcador, 1)
        texto = antes.rstrip("\n") + "\n\n" + "\n".join(entrada) + "\n" + marcador + despues
    else:
        texto += "\n\n" + "\n".join(entrada)
    BITACORA_MD.write_text(texto + "\n", encoding="utf-8", newline="\n")


# ---------- Comandos ----------

def correr_base():
    estado_archivo = "data/state_base.json"
    borrar_estado(estado_archivo)

    print("\n### Primera corrida: 12 consultas públicas")
    carpeta = inbox_temporal(PUBLICAS)
    pedidos_1 = correr_procesador(carpeta, estado_archivo)
    errores_1 = [q for q, r in leer_estado(estado_archivo).items() if r.get("status") == "error"]

    print("\n### Segunda corrida: mismo inbox")
    pedidos_2 = correr_procesador(carpeta, estado_archivo)

    print("\n### Se agrega la consulta_013")
    shutil.copy(INBOX / "consulta_013.txt", carpeta / "consulta_013.txt")
    pedidos_3 = correr_procesador(carpeta, estado_archivo)

    print("\n### Se agregan los casos propios 014 y 015")
    for qid in ("consulta_014", "consulta_015"):
        shutil.copy(INBOX / f"{qid}.txt", carpeta / f"{qid}.txt")
    correr_procesador(carpeta, estado_archivo)
    shutil.rmtree(carpeta, ignore_errors=True)

    estado = leer_estado(estado_archivo)
    guardar_resultados(estado_archivo, "linea_de_base.json")
    ids = PUBLICAS + PROPIAS
    tabla, puntos = tabla_resultados(estado, ids)
    coinciden = sum(1 for q in ids if not evaluar(q, estado.get(q))[1])

    integracion = "\n".join([
        "| Caso | Esperado | Obtenido | Conclusión |",
        "|---|---|---|---|",
        f"| I1 | Las 12 consultas llegan a n8n y quedan guardadas | {len(pedidos_1)} pedidos; {12 - len(errores_1)} guardadas con respuesta, {len(errores_1)} en error | "
        f"{'Coincide' if len(pedidos_1) == 12 and not errores_1 else 'Revisar los errores en la tabla de resultados'} |",
        f"| I2 | Segunda corrida: ningún pedido nuevo | {len(pedidos_2)} pedidos ({', '.join(pedidos_2) or 'ninguno'}) | "
        f"{'Coincide' if not pedidos_2 else 'Solo se reintentaron consultas en error' if set(pedidos_2) <= set(errores_1) else 'Revisar'} |",
        f"| I3 | Se agrega la 013: se procesa solo ella | Pedidos: {', '.join(pedidos_3) or 'ninguno'} | "
        f"{'Coincide' if pedidos_3 == ['consulta_013'] else 'Revisar'} |",
    ])

    escribir_entorno()
    reemplazar_bloque("integracion", integracion)
    reemplazar_bloque("base", f"Puntaje: {puntos} de {3 * len(ids)} (estado, categoría y contenido). "
                              f"Coinciden con lo esperado: {coinciden} de {len(ids)}.\n\n{tabla}")
    reemplazar_bloque("limitaciones", limitaciones(estado, ids))

    fallaron = [q[-3:] for q in ids if evaluar(q, estado.get(q))[1]]
    agregar_a_bitacora("línea de base", [
        f"{autor()} corrió las 12 consultas públicas y los 3 casos propios contra el workflow publicado (`python pruebas/correr_pruebas.py base`).",
        f"Coinciden con lo esperado {coinciden} de {len(ids)}." + (f" No coinciden: {', '.join(fallaron)}." if fallaron else ""),
        f"Segunda corrida con el mismo inbox: {len(pedidos_2)} pedidos nuevos. La consulta 013 agregada después: {'se procesó sola' if pedidos_3 == ['consulta_013'] else 'revisar'}.",
        "Detalle en `docs/pruebas.md` y respuestas completas en `pruebas/resultados/linea_de_base.json`.",
        "Próximos pasos: agregar al prompt las dos reglas que faltan y repetir la corrida.",
    ])
    print(f"\nListo: {coinciden} de {len(ids)} coinciden. Resultados en docs/pruebas.md.")


def correr_mejora():
    base = leer_estado("data/state_base.json")
    if not base:
        sys.exit("ERROR: primero hay que correr la línea de base (python pruebas/correr_pruebas.py base).")

    estado_archivo = "data/state_mejora.json"
    borrar_estado(estado_archivo)
    ids = PUBLICAS + PROPIAS
    carpeta = inbox_temporal(ids)
    correr_procesador(carpeta, estado_archivo)
    shutil.rmtree(carpeta, ignore_errors=True)
    mejora = leer_estado(estado_archivo)
    guardar_resultados(estado_archivo, "mejora.json")

    filas = ["| Caso | Línea de base | Con la mejora | ¿Mejoró? |", "|---|---|---|---|"]
    total_base = total_mejora = 0
    for qid in ids:
        p_base, _ = evaluar(qid, base.get(qid))
        p_mejora, _ = evaluar(qid, mejora.get(qid))
        total_base += p_base
        total_mejora += p_mejora
        cambio = "Sí" if p_mejora > p_base else "Empeoró" if p_mejora < p_base else "Igual"
        filas.append(f"| {qid[-3:]} | {resumen_resultado(base.get(qid))} ({p_base}/3) | "
                     f"{resumen_resultado(mejora.get(qid))} ({p_mejora}/3) | {cambio} |")

    if total_mejora >= total_base:
        decision = (f"**Conservamos la mejora:** sumó {total_mejora} puntos contra {total_base} de la línea de base"
                    + (" y las dos reglas son parte de la política de la consigna." if total_mejora == total_base else "."))
        conservar = True
    else:
        decision = (f"**Descartamos la mejora:** sumó {total_mejora} puntos contra {total_base} de la línea de base. "
                    "Volvimos al prompt anterior.")
        conservar = False

    tabla_mejora, _ = tabla_resultados(mejora, ids)
    reemplazar_bloque("mejora", "\n".join(filas) + f"\n\n{decision}\n\nResultados completos con la mejora:\n\n{tabla_mejora}")
    if conservar:
        reemplazar_bloque("limitaciones", limitaciones(mejora, ids))

    agregar_a_bitacora("mejora del prompt", [
        f"Se agregaron al prompt las dos reglas que faltaban y {autor()} repitió las 15 consultas (`python pruebas/correr_pruebas.py mejora`).",
        f"Puntaje: {total_base} en la línea de base y {total_mejora} con la mejora.",
        decision.replace("**", ""),
        "Detalle en `docs/pruebas.md`.",
    ])
    print(f"\nListo: base {total_base} puntos, mejora {total_mejora}. "
          f"{'Se conserva' if conservar else 'Se descarta: quitar las dos reglas del prompt en n8n y volver a publicar'}.")


def correr_tecnicas():
    config = cargar_config()
    filas = ["| Caso | Condición | Esperado | Obtenido | Conclusión |", "|---|---|---|---|---|"]
    resultados = []

    # T1: consulta vacía
    carpeta = Path(tempfile.mkdtemp(prefix="inbox_"))
    (carpeta / "prueba_vacia.txt").write_text("", encoding="utf-8")
    estado = "data/state_prueba.json"
    borrar_estado(estado)
    pedidos = correr_procesador(carpeta, estado)
    r = leer_estado(estado).get("prueba_vacia", {})
    ok = not pedidos and r.get("status") == "error" and "vacío" in r.get("reason", "")
    filas.append(f"| T1 | Consulta vacía | `error` sin enviarla | {len(pedidos)} pedidos; {r.get('status')}: {r.get('reason')} | {'Coincide' if ok else 'Revisar'} |")
    resultados.append(ok)
    shutil.rmtree(carpeta, ignore_errors=True)

    # T2: respuesta que no cumple el contrato (servidor falso)
    mock = subprocess.Popen([sys.executable, str(PRUEBAS_DIR / "mock_webhook.py")], cwd=BASE_DIR,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    try:
        carpeta = Path(tempfile.mkdtemp(prefix="inbox_"))
        (carpeta / "prueba_fuente_invalida.txt").write_text("prueba", encoding="utf-8")
        borrar_estado(estado)
        correr_procesador(carpeta, estado, webhook_url="http://127.0.0.1:5680")
        r = leer_estado(estado).get("prueba_fuente_invalida", {})
        ok = r.get("status") == "error" and "fuentes" in r.get("reason", "")
        filas.append(f"| T2 | Respuesta con una fuente que no existe (servidor falso) | `error` con el motivo | {r.get('status')}: {r.get('reason')} | {'Coincide' if ok else 'Revisar'} |")
        resultados.append(ok)
        shutil.rmtree(carpeta, ignore_errors=True)
    finally:
        mock.terminate()

    # T3: archivo de estado dañado
    ruta = BASE_DIR / estado
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text('{"roto": ', encoding="utf-8")
    carpeta = inbox_temporal(["consulta_006"])
    try:
        correr_procesador(carpeta, estado)
        mensaje = "terminó sin avisar"
    except ValueError as exc:
        mensaje = str(exc)
    intacto = ruta.read_text(encoding="utf-8") == '{"roto": '
    ok = "dañado" in mensaje and intacto
    filas.append(f"| T3 | Archivo de estado dañado (copia de prueba) | Avisa y no lo pisa | {mensaje}; archivo {'intacto' if intacto else 'modificado'} | {'Coincide' if ok else 'Revisar'} |")
    resultados.append(ok)

    # T4 y T5: fallo de conexión con n8n y recuperación
    borrar_estado(estado)
    correr_procesador(carpeta, estado, webhook_url="http://127.0.0.1:5999/webhook/consultas")
    r = leer_estado(estado).get("consulta_006", {})
    ok4 = r.get("status") == "error"
    filas.append(f"| T4 | n8n inaccesible (puerto cerrado) | `error` con el motivo | {r.get('status')}: {r.get('reason')} | {'Coincide' if ok4 else 'Revisar'} |")
    pedidos = correr_procesador(carpeta, estado, webhook_url=config["webhook_url"])
    r = leer_estado(estado).get("consulta_006", {})
    ok5 = pedidos == ["consulta_006"] and r.get("status") in {"resolved", "needs_review"}
    filas.append(f"| T5 | Se vuelve a correr con n8n disponible | Se reintenta y queda resuelta | {r.get('status')} | {'Coincide' if ok5 else 'Revisar'} |")
    resultados += [ok4, ok5]
    shutil.rmtree(carpeta, ignore_errors=True)
    borrar_estado(estado)

    # Pruebas automáticas
    salida = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "pruebas", "-v"],
                            cwd=BASE_DIR, capture_output=True, text=True)
    EVIDENCIA_UNITTEST.write_text(f"python -m unittest discover -s pruebas -v ({date.today():%d/%m/%Y})\n\n"
                                  f"{salida.stderr}{salida.stdout}", encoding="utf-8")
    linea = next((l for l in salida.stderr.splitlines() if l.startswith("Ran ")), "Ran ? tests")
    ok_u = salida.returncode == 0
    filas.append(f"| U | Pruebas automáticas (`python -m unittest discover -s pruebas -v`) | Todas OK | {linea}, {'OK' if ok_u else 'con fallas'} | {'Coincide' if ok_u else 'Revisar'} (`pruebas/evidencia_unittest.txt`) |")
    resultados.append(ok_u)

    reemplazar_bloque("tecnicas", "\n".join(filas))
    agregar_a_bitacora("comprobaciones técnicas", [
        f"{autor()} corrió las comprobaciones técnicas (`python pruebas/correr_pruebas.py tecnicas`): consulta vacía, contrato incumplido, "
        "estado dañado, n8n inaccesible y recuperación, y las pruebas automáticas.",
        f"Coinciden con lo esperado {sum(resultados)} de {len(resultados)}. Detalle en `docs/pruebas.md`.",
    ])
    print(f"\nListo: {sum(resultados)} de {len(resultados)} comprobaciones coinciden.")


def correr_demo(reset):
    estado = "data/state_demo.json"
    if reset:
        borrar_estado(estado)
        print("Estado de la demo borrado.")
    correr_procesador(BASE_DIR / "presentacion" / "demo", estado)


def main():
    opciones = {"base", "mejora", "tecnicas", "demo"}
    if len(sys.argv) < 2 or sys.argv[1] not in opciones:
        sys.exit(__doc__)
    accion = sys.argv[1]
    if accion == "base":
        correr_base()
    elif accion == "mejora":
        correr_mejora()
    elif accion == "tecnicas":
        correr_tecnicas()
    else:
        correr_demo("--reset" in sys.argv)


if __name__ == "__main__":
    main()
