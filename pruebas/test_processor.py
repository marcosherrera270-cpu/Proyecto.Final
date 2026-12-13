"""Pruebas automáticas del procesador: revisión de respuestas y guardado del estado.

Se corren con: python -m unittest discover -s pruebas -v
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

# Los programas del proyecto están en la carpeta de arriba.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from processor import validate_response, load_state, save_state


def resolved(**cambios):
    r = {"id": "x", "category": "institucion", "status": "resolved",
         "answer": "Texto.", "reason": None, "sources": ["institucion"]}
    r.update(cambios)
    return r


def review(**cambios):
    r = {"id": "x", "category": "fuera_de_alcance", "status": "needs_review",
         "answer": None, "reason": "Motivo.", "sources": []}
    r.update(cambios)
    return r


class TestValidateResponse(unittest.TestCase):
    def malo(self, resp):
        with self.assertRaises(ValueError):
            validate_response(resp, "x")

    def test_resolved_valido(self):
        self.assertEqual(validate_response(resolved(), "x")["status"], "resolved")

    def test_review_valido_sin_fuentes(self):
        self.assertEqual(validate_response(review(), "x")["status"], "needs_review")

    def test_review_valido_con_fuentes(self):
        validate_response(review(sources=["cursos"]), "x")

    def test_faltan_campos(self):
        self.malo({"id": "x", "status": "resolved"})

    def test_id_distinto(self):
        self.malo(resolved(id="otro"))

    def test_categoria_invalida(self):
        self.malo(resolved(category="deportes"))

    def test_status_invalido(self):
        self.malo(resolved(status="error"))

    def test_sources_no_es_lista(self):
        self.malo(resolved(sources="institucion"))

    def test_sources_duplicadas(self):
        self.malo(resolved(sources=["institucion", "institucion"]))

    def test_fuente_invalida(self):
        self.malo(resolved(sources=["horarios"]))

    def test_resolved_answer_vacio(self):
        self.malo(resolved(answer="  "))

    def test_resolved_answer_null(self):
        self.malo(resolved(answer=None))

    def test_resolved_con_reason(self):
        self.malo(resolved(reason="no debería"))

    def test_resolved_sin_fuentes(self):
        self.malo(resolved(sources=[]))

    def test_review_con_answer(self):
        self.malo(review(answer="no debería"))

    def test_review_sin_reason(self):
        self.malo(review(reason=None))

    def test_review_reason_vacio(self):
        self.malo(review(reason="  "))

    def test_tipos_invalidos(self):
        self.malo(resolved(category=["cursos"]))
        self.malo(resolved(status={"a": 1}))
        self.malo(resolved(sources=[["cursos"]]))
        self.malo(resolved(id=5))


class TestState(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "data" / "state.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_inexistente_devuelve_vacio(self):
        self.assertEqual(load_state(self.path), {})

    def test_guardar_y_cargar(self):
        estado = {"a": {"id": "a", "status": "resolved"}}
        save_state(estado, self.path)
        self.assertEqual(load_state(self.path), estado)

    def test_no_deja_archivo_temporal(self):
        save_state({"a": 1}, self.path)
        self.assertFalse(self.path.with_name("state.json.tmp").exists())

    def test_corrupto_da_error_y_no_se_modifica(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{roto", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_state(self.path)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "{roto")

    def test_json_que_no_es_objeto(self):
        self.path.parent.mkdir(parents=True)
        self.path.write_text(json.dumps([1, 2]), encoding="utf-8")
        with self.assertRaises(ValueError):
            load_state(self.path)

    def test_acentos_se_conservan(self):
        save_state({"a": {"answer": "Inscripción"}}, self.path)
        self.assertIn("Inscripción", self.path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()