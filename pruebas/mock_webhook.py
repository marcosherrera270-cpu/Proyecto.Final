"""Servidor falso que imita al workflow, para probar el procesador sin n8n ni Gemini.

Escucha en el puerto 5680. Según el id de la consulta, contesta bien o con un error a propósito.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# Cuántas veces llegó cada id (prueba_500 falla solo la primera vez).
calls = {}

def ok(i):
    return {"id": i, "category": "institucion", "status": "resolved",
            "answer": "Respuesta de prueba.", "reason": None,
            "sources": ["institucion"]}

def review(i):
    return {"id": i, "category": "fuera_de_alcance", "status": "needs_review",
            "answer": None, "reason": "Fuera de alcance.", "sources": []}

def respuesta(i, n):
    """Elige qué contestar según el id: cada prueba_... simula un problema distinto."""
    if i == "prueba_500" and n == 1:
        return 500, None
    if i == "prueba_json_invalido":
        return 200, b"esto no es json"
    if i == "prueba_id_mal":
        return 200, ok("otro_id")
    if i == "prueba_faltan_campos":
        return 200, {"id": i, "status": "resolved"}
    if i == "prueba_resolved_sin_fuente":
        r = ok(i)
        r["sources"] = []
        return 200, r
    if i == "prueba_fuente_invalida":
        r = ok(i)
        r["sources"] = ["horarios"]
        return 200, r
    if i == "prueba_derivar":
        return 200, review(i)
    return 200, ok(i)

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        largo = int(self.headers["Content-Length"])
        body = json.loads(self.rfile.read(largo))
        i = body["id"]
        calls[i] = calls.get(i, 0) + 1
        print("->", i, "(llamada", calls[i], ")")
        code, data = respuesta(i, calls[i])
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if data is None:
            return
        if isinstance(data, bytes):
            self.wfile.write(data)
        else:
            self.wfile.write(json.dumps(data).encode())

HTTPServer(("127.0.0.1", 5680), H).serve_forever()