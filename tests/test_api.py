"""La API expone los servicios existentes sin duplicar su lógica."""

from __future__ import annotations

import platform

platform._wmi = None

import os
import tempfile
import unittest

os.environ["EDUSO_SQLITE"] = os.path.join(tempfile.gettempdir(), f"eduso-pruebas-{os.getpid()}.sqlite")

from fastapi.testclient import TestClient

from apps.api.main import app


class PruebasApi(unittest.TestCase):
    def setUp(self) -> None:
        self.cliente = TestClient(app)
        self.sesion = {"X-Session-Id": "s-" + self._testMethodName.replace("_", "-")}

    def test_salud(self) -> None:
        respuesta = self.cliente.get("/api/v1/health")
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(respuesta.json()["ok"])

    def test_leccion_de_procesos(self) -> None:
        respuesta = self.cliente.get("/api/v1/lessons/procesos")
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()["datos"]
        self.assertIn("proceso", datos["explicacion"].lower())
        self.assertEqual(datos["pregunta_ejemplo"], "¿Qué es un proceso?")

    def test_tutor_rechaza_pregunta_vacia(self) -> None:
        respuesta = self.cliente.post("/api/v1/tutor/query", json={"pregunta": "   "})
        self.assertEqual(respuesta.status_code, 400)

    def test_tutor_clasifica_proceso(self) -> None:
        respuesta = self.cliente.post(
            "/api/v1/tutor/query",
            json={"pregunta": "¿Qué es un proceso?"},
        )
        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()["datos"]
        self.assertEqual(datos["intencion"], "procesos")
        self.assertIn("texto_normalizado", datos)
        self.assertFalse(datos["requiere_reformular"])

    def test_transicion_ilegal_de_proceso(self) -> None:
        creado = self.cliente.post(
            "/api/v1/lab/processes",
            headers=self.sesion,
            json={"nombre": "navegador"},
        )
        self.assertTrue(creado.json()["ok"])
        proceso_id = creado.json()["datos"]["procesos"][0]["id"]
        rechazo = self.cliente.post(
            "/api/v1/lab/processes/transition",
            headers=self.sesion,
            json={"procesoId": proceso_id, "destino": "Ejecutando"},
        )
        self.assertEqual(rechazo.status_code, 200)
        self.assertFalse(rechazo.json()["ok"])
        self.assertIn("Nuevo", rechazo.json()["mensaje"])

    def test_memoria_sin_espacio(self) -> None:
        self.cliente.post(
            "/api/v1/lab/memory/allocate",
            headers=self.sesion,
            json={"procesoId": 1, "megabytes": 10},
        )
        rechazo = self.cliente.post(
            "/api/v1/lab/memory/allocate",
            headers=self.sesion,
            json={"procesoId": 2, "megabytes": 100},
        )
        self.assertFalse(rechazo.json()["ok"])
        self.assertIn("90", rechazo.json()["mensaje"])

    def test_terminal_no_ejecuta_comandos_desconocidos(self) -> None:
        respuesta = self.cliente.post(
            "/api/v1/lab/terminal",
            headers=self.sesion,
            json={"linea": "rm practicas"},
        )
        self.assertFalse(respuesta.json()["ok"])

    def test_reto_evalua_la_pregunta_actual(self) -> None:
        actual = self.cliente.get("/api/v1/assessments", headers=self.sesion)
        pregunta = actual.json()["datos"]["pregunta"]
        respuesta = self.cliente.post(
            "/api/v1/assessments/answer",
            headers=self.sesion,
            json={"preguntaId": pregunta["id"], "opcion": 0},
        )
        self.assertTrue(respuesta.json()["ok"])
        self.assertIn("acierto", respuesta.json()["datos"])

    def test_la_mision_entrega_xp_una_sola_vez(self) -> None:
        encabezado = {"X-Session-Id": "s-mision-recompensa"}
        inicio = self.cliente.post("/api/v1/missions/system-recovery/start", headers=encabezado)
        self.assertTrue(inicio.json()["ok"])
        esencial = self.cliente.post(
            "/api/v1/missions/system-recovery/terminate",
            headers=encabezado,
            json={"procesoId": 100},
        )
        self.assertFalse(esencial.json()["ok"])
        causa = self.cliente.post(
            "/api/v1/missions/system-recovery/terminate",
            headers=encabezado,
            json={"procesoId": 310},
        )
        self.assertTrue(causa.json()["ok"])
        texto = {
            "justificacion": "Finalicé el 310, el proceso sin control, por su consumo de CPU y protegí el kernel esencial."
        }
        primera = self.cliente.post(
            "/api/v1/missions/system-recovery/evaluate",
            headers=encabezado,
            json=texto,
        )
        self.assertEqual(primera.json()["datos"]["xp_otorgada"], 120)
        segunda = self.cliente.post(
            "/api/v1/missions/system-recovery/evaluate",
            headers=encabezado,
            json=texto,
        )
        self.assertEqual(segunda.json()["datos"]["xp_otorgada"], 0)
        progreso = self.cliente.get("/api/v1/learning/progress", headers=encabezado)
        self.assertEqual(progreso.json()["datos"]["xp"], 120)
        self.assertEqual(progreso.json()["datos"]["nivel"], 2)

    def test_hay_once_lecciones_y_la_clasificacion_es_del_modelo(self) -> None:
        lecciones = self.cliente.get("/api/v1/lessons")
        self.assertEqual(len(lecciones.json()["datos"]["lecciones"]), 11)
        clasificacion = self.cliente.post("/api/v1/ai/classify", json={"pregunta": "¿Qué es un proceso?"})
        self.assertEqual(clasificacion.status_code, 200)
        self.assertEqual(clasificacion.json()["datos"]["intencion"], "procesos")
        self.assertGreater(clasificacion.json()["datos"]["latencia_ms"], 0)

    def test_el_ingreso_usa_sqlite_y_rechaza_una_clave_mala(self) -> None:
        rechazo = self.cliente.post("/api/v1/auth/login", json={"usuario": "estudiante", "clave": "incorrecta"})
        self.assertEqual(rechazo.status_code, 401)
        ingreso = self.cliente.post("/api/v1/auth/login", json={"usuario": "estudiante", "clave": "eduso-demo"})
        self.assertEqual(ingreso.status_code, 200)
        self.assertEqual(ingreso.json()["datos"]["sesionId"], "demo-estudiante")
        motor = self.cliente.get("/api/v1/persistence")
        self.assertEqual(motor.json()["datos"]["motor"], "sqlite")

    def test_sesion_ausente(self) -> None:
        respuesta = self.cliente.get("/api/v1/lab/processes")
        self.assertEqual(respuesta.status_code, 400)


if __name__ == "__main__":
    unittest.main()
