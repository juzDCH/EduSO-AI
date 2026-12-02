"""Páginas, marcos, fallos de página e intercambio didáctico."""

from __future__ import annotations

import unittest

from src.modules.memoria_virtual import MemoriaVirtual


class PruebasMemoriaVirtual(unittest.TestCase):
    def setUp(self) -> None:
        self.virtual = MemoriaVirtual()

    def test_el_primer_acceso_falla_y_el_segundo_acierta(self) -> None:
        fallo = self.virtual.acceder(0)
        self.assertTrue(fallo.ok)
        self.assertEqual(fallo.datos["fallos"], 1)
        self.assertEqual(fallo.datos["traduccion"], {"pagina": 0, "marco": 0})
        acierto = self.virtual.acceder(0)
        self.assertIn("Acierto", acierto.mensaje)
        self.assertEqual(acierto.datos["aciertos"], 1)
        self.assertEqual(acierto.datos["fallos"], 1)
        self.assertEqual(acierto.datos["intercambios"], 0)

    def test_fifo_manda_la_pagina_mas_antigua_al_intercambio(self) -> None:
        for pagina in range(4):
            self.assertTrue(self.virtual.acceder(pagina).ok)
        quinta = self.virtual.acceder(4)
        self.assertTrue(quinta.ok)
        self.assertEqual(quinta.datos["intercambios"], 1)
        self.assertEqual(quinta.datos["intercambio"], [{"ranura": 0, "pagina": 0}])
        regreso = self.virtual.acceder(0)
        self.assertIn("intercambio", regreso.mensaje)
        self.assertEqual(regreso.datos["traduccion"]["pagina"], 0)
        self.assertEqual(regreso.datos["intercambios"], 2)
        self.assertTrue(any(ranura["pagina"] == 1 for ranura in regreso.datos["intercambio"]))

    def test_rechaza_una_pagina_invalida_sin_contar_fallo(self) -> None:
        self.assertFalse(self.virtual.acceder(6).ok)
        self.assertFalse(self.virtual.acceder(True).ok)
        self.assertEqual(self.virtual.consultar().datos["fallos"], 0)

    def test_reiniciar_vacia_marcos_y_disco(self) -> None:
        self.virtual.acceder(1)
        limpio = self.virtual.reiniciar()
        self.assertTrue(limpio.ok)
        self.assertEqual(limpio.datos["fallos"], 0)
        self.assertEqual(limpio.datos["intercambio"], [])
        self.assertTrue(all(marco["pagina"] is None for marco in limpio.datos["marcos"]))

    def test_sesiones_independientes(self) -> None:
        self.virtual.acceder(2)
        self.assertEqual(MemoriaVirtual().consultar().datos["fallos"], 0)
