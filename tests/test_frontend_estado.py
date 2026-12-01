"""La navegación sigue el catálogo y no da por listo un módulo pendiente."""

from __future__ import annotations

import unittest
from pathlib import Path

from src.navegacion import (
    VISTAS,
    buscar_modulo,
    esta_listo,
    etiqueta_estado,
    vista_de_modulo,
)
from src.modules.quizzes import SesionRetos
from src.modules.terminal import TerminalSimulada


class PruebasEstadoFrontend(unittest.TestCase):
    def test_el_catalogo_decide_que_pantalla_se_habilita(self) -> None:
        self.assertTrue(esta_listo("tutor"))
        self.assertTrue(esta_listo("terminal"))
        self.assertTrue(esta_listo("retos"))
        self.assertTrue(esta_listo("procesos"))
        self.assertTrue(esta_listo("memoria"))
        self.assertFalse(esta_listo("inexistente"))

    def test_las_vistas_cubren_inicio_tutor_y_modulos(self) -> None:
        for clave in ("tutor", "procesos", "memoria", "terminal", "retos"):
            self.assertIn(vista_de_modulo(clave), VISTAS)
        self.assertIsNone(vista_de_modulo("otro"))
        self.assertIsNone(buscar_modulo("otro"))

    def test_etiqueta_de_estado(self) -> None:
        self.assertEqual(etiqueta_estado(True), "Listo")
        self.assertEqual(etiqueta_estado(False), "En desarrollo")

    def test_la_terminal_y_los_retos_entregan_lo_que_muestra_la_interfaz(self) -> None:
        terminal = TerminalSimulada()
        ruta = terminal.ejecutar("pwd").datos["ruta_actual"]
        self.assertEqual(ruta, "/home/estudiante")
        creado = terminal.ejecutar("mkdir practicas")
        self.assertTrue(creado.ok)
        self.assertIn("explicacion", creado.datos)
        self.assertFalse(creado.datos["limpiar_pantalla"])
        self.assertTrue(terminal.ejecutar("cd practicas").ok)
        listado = terminal.ejecutar("ls")
        self.assertEqual(listado.datos["ruta_actual"], "/home/estudiante/practicas")
        self.assertIn("salida", listado.datos)
        limpio = terminal.ejecutar("clear")
        self.assertTrue(limpio.datos["limpiar_pantalla"])
        invalido = terminal.ejecutar("rm practicas")
        self.assertFalse(invalido.ok)
        self.assertTrue(invalido.mensaje)

        sesion = SesionRetos()
        actual = sesion.siguiente_pregunta().datos
        self.assertFalse(actual["finalizado"])
        pregunta = actual["pregunta"]
        resultado = sesion.responder(pregunta["id"], 0)
        self.assertTrue(resultado.ok)
        self.assertIn("acierto", resultado.datos)
        self.assertIn("explicacion", resultado.datos)
        self.assertIn("opcion_correcta", resultado.datos)
        self.assertLess(resultado.datos["opcion_correcta"], len(pregunta["opciones"]))

    def test_la_app_conserva_la_eleccion_de_temas_y_el_tutor(self) -> None:
        app = Path("app.py").read_text(encoding="utf-8")
        for vista in VISTAS:
            self.assertIn(vista, app)
        self.assertIn("ServicioTutor", app)
        self.assertIn("TerminalSimulada", app)
        self.assertIn("SesionRetos", app)
        self.assertIn("SimuladorProcesos", app)
        self.assertIn("LaboratorioMemoria", app)
        self.assertNotIn("subprocess", app)


if __name__ == "__main__":
    unittest.main()
