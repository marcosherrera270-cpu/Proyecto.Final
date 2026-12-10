import json
import os
import sys
import time

from http_client import call_n8n, WebhookError
from processor import load_config, validate_response


def main():
    if len(sys.argv) < 2:
        print('Uso: python preguntar.py "tu pregunta"')
        sys.exit(1)

    pregunta = " ".join(sys.argv[1:])
    qid = "manual_" + time.strftime("%H%M%S")
    url = os.environ.get("WEBHOOK_URL") or load_config()["webhook_url"]

    try:
        respuesta = call_n8n(url, {"id": qid, "question": pregunta})
        print(json.dumps(respuesta, ensure_ascii=False, indent=2))
        validate_response(respuesta, qid)
        print("\nVALIDO: cumple el contrato")
    except (WebhookError, ValueError) as exc:
        print("\nERROR:", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()