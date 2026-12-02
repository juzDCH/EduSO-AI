"""Transiciones válidas e inválidas del simulador de procesos."""

from __future__ import annotations

import json
import unittest

from src.modules.processes import ESTADOS, SimuladorProcesos


class PruebasProcesos(unittest.TestCase):
    def setUp(self) -> None:
        self.simulador = SimuladorProcesos()

    def test_crea_con_id_estable_y_rechaza_nombre_vacio(self) -> None:
        self.assertFalse(self.simulador.crear("   ").ok)
        self.assertEqual(self.simulador.consultar().datos["procesos"], [])
        primero = self.simulador.crear("navegador")
        segundo = self.simulador.crear("editor")
        self.assertTrue(primero.ok)
        self.assertEqual(primero.datos["procesos"][0]["id"], 1)
        self.assertEqual(primero.datos["procesos"][0]["estado"], "Nuevo")
        self.assertEqual(segundo.datos["procesos"][1]["id"], 2)
        json.dumps(segundo.a_dict())

    def test_recorre_las_transiciones_validas(self) -> None:
        self.simulador.crear("compilador")
        recorrido = ("Listo", "Ejecutando", "Esperando", "Listo", "Ejecutando", "Terminado")
        for destino in recorrido:
            with self.subTest(destino=destino):
                resultado = self.simulador.transicionar(1, destino)
                self.assertTrue(resultado.ok)
                self.assertEqual(resultado.datos["procesos"][0]["estado"], destino)
                self.assertTrue(resultado.datos["historial"][-1]["explicacion"])
        self.assertFalse(self.simulador.transicionar(1, "Listo").ok)
        self.assertEqual(self.simulador.consultar().datos["procesos"][0]["estado"], "Terminado")

    def test_rechaza_transiciones_invalidas_sin_cambiar_el_estado(self) -> None:
        self.simulador.crear("reproductor")
        for destino in ESTADOS:
            if destino == "Listo":
                continue
            with self.subTest(destino=destino):
                resultado = self.simulador.transicionar(1, destino)
                self.assertFalse(resultado.ok)
                self.assertEqual(self.simulador.consultar().datos["procesos"][0]["estado"], "Nuevo")
        self.assertFalse(self.simulador.transicionar(99, "Listo").ok)
        self.assertFalse(self.simulador.transicionar(True, "Listo").ok)
        ejecucion = self.simulador.transicionar(1, "Listo")
        self.assertTrue(ejecucion.ok)
        self.assertTrue(self.simulador.transicionar(1, "Ejecutando").ok)
        self.assertTrue(self.simulador.transicionar(1, "Listo").ok)

    def test_sesiones_independientes(self) -> None:
        self.simulador.crear("uno")
        self.assertEqual(SimuladorProcesos().consultar().datos["procesos"], [])


class PruebasAtributos(unittest.TestCase):
    def test_guarda_cifras_didacticas_y_protege_un_esencial(self) -> None:
        simulador = SimuladorProcesos()
        creado = simulador.crear("kernel", cpu=8, memoria_mb=4, prioridad=1, tipo="sistema", esencial=True)
        self.assertTrue(creado.ok)
        proceso = creado.datos["procesos"][0]
        self.assertEqual(proceso["cpu"], 8)
        self.assertEqual(proceso["esencial"], True)
        self.assertTrue(simulador.transicionar(1, "Listo").ok)
        self.assertTrue(simulador.transicionar(1, "Ejecutando").ok)
        self.assertEqual(simulador.consultar().datos["procesos"][0]["turnos"], 1)
        pausa = simulador.pausar(1)
        self.assertTrue(pausa.ok)
        self.assertEqual(pausa.datos["procesos"][0]["estado"], "Esperando")
        self.assertTrue(simulador.reanudar(1).ok)
        self.assertEqual(simulador.consultar().datos["procesos"][0]["estado"], "Listo")
        self.assertTrue(simulador.cambiar_prioridad(1, 0).ok)
        self.assertTrue(simulador.transicionar(1, "Ejecutando").ok)
        self.assertFalse(simulador.transicionar(1, "Terminado").ok)
        self.assertEqual(simulador.consultar().datos["procesos"][0]["estado"], "Ejecutando")
        self.assertIn("didácticos", simulador.consultar().datos["nota"])


if __name__ == "__main__":
    unittest.main()
