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
    state_path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = state_path.with_name(state_path.name + ".tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(state, file, ensure_ascii=False, indent=2)
        file.write("\n")

    temp_path.replace(state_path)


def validate_response(result, expected_id):
    required = {
        "id",
        "category",
        "status",
        "answer",
        "reason",
        "sources",
    }

    if not required.issubset(result.keys()):
        raise ValueError("La respuesta no contiene todos los campos requeridos")

    if result["id"] != expected_id:
        raise ValueError("El ID recibido no coincide con el ID enviado")

    if result["category"] not in CATEGORIES:
        raise ValueError("Categoría inválida")

    if result["status"] not in {"resolved", "needs_review"}:
        raise ValueError("Estado funcional inválido")

    if not isinstance(result["sources"], list):
        raise ValueError("El campo sources debe ser una lista")

    if len(result["sources"]) != len(set(result["sources"])):
        raise ValueError("El campo sources contiene duplicados")

    if any(source not in VALID_SOURCES for source in result["sources"]):
        raise ValueError("La respuesta contiene fuentes inválidas")

    if result["status"] == "resolved":
        if not isinstance(result["answer"], str) or not result["answer"].strip():
            raise ValueError("Una respuesta resolved debe contener answer")

        if result["reason"] is not None:
            raise ValueError("Una respuesta resolved debe tener reason null")

        if not result["sources"]:
            raise ValueError("Una respuesta resolved debe citar al menos una fuente")

    if result["status"] == "needs_review":
        if result["answer"] is not None:
            raise ValueError("Una respuesta needs_review debe tener answer null")

        if not isinstance(result["reason"], str) or not result["reason"].strip():
            raise ValueError("Una derivación debe explicar el motivo")

    return result


def process_queries():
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
    print(" SISTEMA DE GESTION DE CONSULTAS")
    print("===================================\n")

    for file_path in files:
        query_id = file_path.stem

        previous = state.get(query_id, {})

        if previous.get("status") in {"resolved", "needs_review"}:
            print(f"[OMITIDA] {query_id}: ya fue procesada")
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
    print(" RESUMEN DE EJECUCION")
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
