"""La CNN aprende figuras generadas y la RNN aprende textos repetidos."""

from __future__ import annotations

import json
import platform
from pathlib import Path

platform._wmi = None

import unittest

import numpy as np

from src.almacen import AlmacenSQLite
from src.cnn_hardware import (
    CLASES,
    ROOT,
    RUTA_REPORTE,
    RedConvolucional,
    _lote,
    clasificar_ejemplo,
    figura,
    preparar_fotografia,
)
from src.rnn_intenciones import LARGO, RedRecurrente, _codificar


class PruebasRedes(unittest.TestCase):
    def test_la_cnn_separa_figuras_generadas(self) -> None:
        rng = np.random.default_rng(1)
        entrenamiento_x, entrenamiento_y = _lote(80, rng)
        prueba_x, prueba_y = _lote(20, np.random.default_rng(2))
        red = RedConvolucional(1)
        red.entrenar(entrenamiento_x, entrenamiento_y, epocas=8, lote=16)
        aciertos = float((red.predecir(prueba_x) == prueba_y).mean())
        self.assertGreater(aciertos, 0.75)
        self.assertEqual(len(CLASES), 4)
        self.assertEqual(figura("cpu", np.random.default_rng(0)).shape, (16, 16))

    def test_la_cnn_de_produccion_lee_fotografias(self) -> None:
        reporte = json.loads(RUTA_REPORTE.read_text(encoding="utf-8"))
        self.assertTrue(reporte["fotografias_reales"])
        self.assertEqual(reporte["ejemplos_prueba"], 12)
        self.assertEqual(sum(item["real"] == item["predicha"] for item in reporte["prueba"]), 5)
        imagen = preparar_fotografia((ROOT / "data" / "hardware" / "cpu" / "01.jpg").read_bytes())
        self.assertEqual(imagen.shape, (32, 32))
        resultado = clasificar_ejemplo("cpu/01.jpg")
        self.assertIn(resultado["clase_predicha"], CLASES)
        self.assertEqual(resultado["origen"], "fotografia")
        self.assertGreater(Path(ROOT / "data" / "hardware" / "manifiesto.csv").stat().st_size, 0)

    def test_la_rnn_aprende_dos_textos_distintos(self) -> None:
        textos = ["aaaa proceso"] * 6 + ["zzzz memoria"] * 6
        etiquetas = np.array([0] * 6 + [1] * 6)
        vocabulario = {caracter: indice + 1 for indice, caracter in enumerate(sorted(set("".join(textos))))}
        codigos = _codificar(textos, vocabulario)
        self.assertEqual(codigos.shape[1], LARGO)
        red = RedRecurrente(len(vocabulario) + 1, 2, semilla=1)
        red.entrenar(codigos, etiquetas, epocas=12, lote=6, lr=0.05)
        predichas = red.predecir(codigos)
        self.assertGreaterEqual(float((predichas == etiquetas).mean()), 0.8)

    def test_sqlite_guarda_el_progreso_y_verifica_la_clave(self) -> None:
        almacen = AlmacenSQLite(":memory:")
        self.assertIsNone(almacen.leer_progreso("s-nueva-0001"))
        almacen.guardar_progreso("s-nueva-0001", 120, ["system-recovery"])
        self.assertEqual(almacen.leer_progreso("s-nueva-0001")["xp"], 120)
        self.assertEqual(almacen.verificar("estudiante", "eduso-demo"), "Estudiante de demostración")
        self.assertIsNone(almacen.verificar("estudiante", "otra-clave"))
        self.assertEqual(almacen.describir()["motor"], "sqlite")
