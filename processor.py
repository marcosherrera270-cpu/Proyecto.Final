"""Procesador de consultas del Centro Horizonte.

Lee cada consulta de la carpeta de entrada, la manda a n8n, revisa que la
respuesta cumpla el contrato y guarda el resultado en el archivo de estado.
"""

import json
import sys
from pathlib import Path

from http_client import call_n8n, WebhookError


BASE_DIR = Path(__file__).resolve().parent

CATEGORIES = {
    "institucion",
    "cursos",
    "inscripciones",
    "horarios",
    "calendario",
    "certificaciones",
    "fuera_de_alcance",
}

VALID_SOURCES = {
    "institucion",
    "cursos",
    "inscripciones",
    "calendario",
    "certificaciones",
}


def load_config():
    """Lee config.json y controla que estén los tres datos que necesitamos."""
    config_path = BASE_DIR / "config.json"

    if not config_path.exists():
        raise FileNotFoundError("No se encontró config.json")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    for key in ("webhook_url", "inbox_dir", "state_file"):
        if not config.get(key):
            raise ValueError(f"Falta la configuración: {key}")

    return config


def load_state(state_path):
    """Lee el archivo de estado. Si no existe, empezamos de cero; si está dañado, frenamos sin tocarlo."""
    if not state_path.exists():
        return {}

    try:
        with state_path.open("r", encoding="utf-8") as file:
            state = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"El archivo de estado está dañado: {state_path}"
        ) from exc

    if not isinstance(state, dict):
        raise ValueError("El archivo de estado debe contener un objeto JSON")

    return state


def save_state(state, state_path):
    """Guarda el estado en un archivo temporal y después lo reemplaza, para no dejarlo a medias."""
    state_path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = state_path.with_name(state_path.name + ".tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)
        file.write("\n")

    temp_path.replace(state_path)


def validate_response(result, expected_id):
    """Controla que la respuesta de n8n cumpla el contrato. Si algo no cumple, avisa con ValueError."""
    required = {
        "id",
        "category",
        "status",
        "answer",
        "reason",
        "sources",
    }

    if not required.issubset(result.keys()):
        raise ValueError("A la respuesta le faltan campos del contrato")

    for field in ("id", "category", "status"):
        if not isinstance(result[field], str):
            raise ValueError(f"El campo {field} debe ser texto")

    if not isinstance(result["sources"], list) or not all(
        isinstance(source, str) for source in result["sources"]
    ):
        raise ValueError("El campo sources debe ser una lista de textos")

    if result["id"] != expected_id:
        raise ValueError("El id de la respuesta no coincide con el de la consulta")

    if result["category"] not in CATEGORIES:
        raise ValueError("La categoría no es una de las permitidas")

    if result["status"] not in {"resolved", "needs_review"}:
        raise ValueError("El estado tiene que ser resolved o needs_review")

    if len(result["sources"]) != len(set(result["sources"])):
        raise ValueError("La lista de fuentes tiene repetidos")

    if any(source not in VALID_SOURCES for source in result["sources"]):
        raise ValueError("La respuesta contiene fuentes inválidas")

    if result["status"] == "resolved":
        if not isinstance(result["answer"], str) or not result["answer"].strip():
            raise ValueError("Una respuesta resuelta tiene que traer el texto de la respuesta")

        if result["reason"] is not None:
            raise ValueError("Una respuesta resuelta no lleva motivo de derivación")

        if not result["sources"]:
            raise ValueError("Una respuesta resuelta tiene que citar al menos una fuente")

    if result["status"] == "needs_review":
        if result["answer"] is not None:
            raise ValueError("Una consulta derivada no lleva respuesta")

        if not isinstance(result["reason"], str) or not result["reason"].strip():
            raise ValueError("Una consulta derivada tiene que explicar el motivo")

    return result


def process_queries():
    """Recorre la carpeta de entrada y procesa las consultas que no están terminadas."""
    config = load_config()

    webhook_url = config["webhook_url"]
    inbox_dir = BASE_DIR / config["inbox_dir"]
    state_path = BASE_DIR / config["state_file"]

    if not inbox_dir.is_dir():
        raise FileNotFoundError(
            f"No se encontró la carpeta de consultas: {inbox_dir}"
        )

    state = load_state(state_path)

    files = sorted(inbox_dir.glob("*.txt"))

    processed = 0
    skipped = 0
    errors = 0

    print("\n===================================")
    print(" SISTEMA DE GESTIÓN DE CONSULTAS")
    print("===================================\n")

    for file_path in files:
        # El nombre del archivo, sin la extensión, es el identificador de la consulta.
        query_id = file_path.stem

        previous = state.get(query_id, {})

        if previous.get("status") in {"resolved", "needs_review"}:
            print(f"[OMITIDA] {query_id}: ya estaba terminada")
            skipped += 1
            continue

        print(f"[PROCESANDO] {query_id}")

        try:
            question = file_path.read_text(encoding="utf-8").strip()

            if not question:
                raise ValueError("El archivo de consulta está vacío")

            payload = {
                "id": query_id,
                "question": question,
            }

            result = call_n8n(webhook_url, payload)

            result = validate_response(result, query_id)

            state[query_id] = result
            save_state(state, state_path)

            processed += 1

            print(f"[OK] Estado: {result['status']}")
            print(f"[OK] Categoría: {result['category']}")

        except (WebhookError, ValueError, OSError) as exc:
            # Falla técnica: la anotamos como error y se reintenta en la próxima ejecución.
            state[query_id] = {
                "id": query_id,
                "status": "error",
                "reason": str(exc),
            }

            save_state(state, state_path)

            errors += 1
            print(f"[ERROR] {query_id}: {exc}")

        print()

    print("===================================")
    print(" RESUMEN DE LA EJECUCIÓN")
    print("===================================")
    print(f"Consultas encontradas: {len(files)}")
    print(f"Procesadas: {processed}")
    print(f"Omitidas: {skipped}")
    print(f"Errores: {errors}")
    print(f"Archivo de estado: {state_path}")
    print("===================================\n")


if __name__ == "__main__":
    try:
        process_queries()
    except Exception as exc:
        print(f"\nERROR FATAL: {exc}")
        sys.exit(1)
