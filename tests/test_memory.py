"""Asignación, falta de espacio y liberación de la RAM ficticia."""

from __future__ import annotations

import json
import unittest

from src.modules.memory import CAPACIDAD_MB, LaboratorioMemoria


class PruebasMemoria(unittest.TestCase):
    def setUp(self) -> None:
        self.memoria = LaboratorioMemoria()

    def test_asigna_y_libera_sin_tocar_otro_bloque(self) -> None:
        self.assertEqual(self.memoria.consultar().datos["total_mb"], CAPACIDAD_MB)
        self.assertEqual(self.memoria.consultar().datos["libre_mb"], 100)
        primero = self.memoria.asignar(1, 40)
        segundo = self.memoria.asignar(2, 25)
        self.assertTrue(primero.ok)
        self.assertEqual(primero.datos["bloques"][0]["id"], 1)
        self.assertEqual(segundo.datos["usado_mb"], 65)
        self.assertEqual(segundo.datos["libre_mb"], 35)
        liberado = self.memoria.liberar(1)
        self.assertTrue(liberado.ok)
        self.assertEqual(liberado.datos["bloques"], [
            {"id": 2, "proceso_id": 2, "megabytes": 25, "inicio_mb": 40},
        ])
        self.assertEqual(liberado.datos["huecos"], [
            {"inicio_mb": 0, "megabytes": 40},
            {"inicio_mb": 65, "megabytes": 35},
        ])
        self.assertEqual(liberado.datos["libre_mb"], 75)
        json.dumps(liberado.a_dict())

    def test_rechaza_datos_invalidos_y_falta_de_espacio(self) -> None:
        self.assertFalse(self.memoria.asignar(0, 10).ok)
        self.assertFalse(self.memoria.asignar(True, 10).ok)
        self.assertFalse(self.memoria.asignar(1, 0).ok)
        self.assertFalse(self.memoria.asignar(1, True).ok)
        self.assertFalse(self.memoria.asignar(1, 101).ok)
        self.assertEqual(self.memoria.consultar().datos["bloques"], [])
        self.assertTrue(self.memoria.asignar(3, 80).ok)
        self.assertFalse(self.memoria.asignar(3, 21).ok)
        self.assertEqual(self.memoria.consultar().datos["usado_mb"], 80)
        self.assertTrue(self.memoria.asignar(3, 20).ok)

    def test_liberar_un_bloque_inexistente_no_cambia_el_estado(self) -> None:
        self.memoria.asignar(4, 15)
        antes = self.memoria.consultar().datos
        self.assertFalse(self.memoria.liberar(99).ok)
        self.assertFalse(self.memoria.liberar(True).ok)
        self.assertEqual(self.memoria.consultar().datos, antes)

    def test_la_fragmentacion_impide_un_bloque_aunque_sobre_suma(self) -> None:
        self.memoria.asignar(1, 30)
        self.memoria.asignar(2, 10)
        self.memoria.asignar(3, 30)
        self.memoria.asignar(4, 10)
        self.memoria.asignar(5, 20)
        self.memoria.liberar(2)
        self.memoria.liberar(4)
        resultado = self.memoria.asignar(6, 15)
        self.assertFalse(resultado.ok)
        self.assertIn("fragmentación", resultado.mensaje)
        self.assertEqual(resultado.datos["libre_mb"], 20)

    def test_sesiones_independientes(self) -> None:
        self.memoria.asignar(1, 10)
        self.assertEqual(LaboratorioMemoria().consultar().datos["usado_mb"], 0)


if __name__ == "__main__":
    unittest.main()
