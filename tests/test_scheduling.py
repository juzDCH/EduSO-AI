"""FCFS y Round Robin se comprueban con un caso calculado a mano."""

from __future__ import annotations

import unittest

from src.modules.scheduling import planificar

TRABAJOS = [
    {"id": "A", "llegada": 0, "rafaga": 4},
    {"id": "B", "llegada": 0, "rafaga": 3},
]


class PruebasPlanificacion(unittest.TestCase):
    def test_fcfs_del_caso_conocido(self) -> None:
        resultado = planificar("FCFS", TRABAJOS)
        self.assertTrue(resultado.ok)
        self.assertEqual(resultado.datos["gantt"], [{"id": "A", "inicio": 0, "fin": 4}, {"id": "B", "inicio": 4, "fin": 7}])
        espera = {fila["id"]: fila["espera"] for fila in resultado.datos["procesos"]}
        self.assertEqual(espera, {"A": 0, "B": 4})
        self.assertEqual(resultado.datos["espera_promedio"], 2)

    def test_round_robin_quantum_dos(self) -> None:
        resultado = planificar("RR", TRABAJOS, quantum=2)
        self.assertTrue(resultado.ok)
        self.assertEqual(
            resultado.datos["gantt"],
            [
                {"id": "A", "inicio": 0, "fin": 2},
                {"id": "B", "inicio": 2, "fin": 4},
                {"id": "A", "inicio": 4, "fin": 6},
                {"id": "B", "inicio": 6, "fin": 7},
            ],
        )
        por_id = {fila["id"]: fila for fila in resultado.datos["procesos"]}
        self.assertEqual(por_id["A"]["espera"], 2)
        self.assertEqual(por_id["A"]["respuesta"], 0)
        self.assertEqual(por_id["B"]["espera"], 4)
        self.assertEqual(por_id["B"]["respuesta"], 2)

    def test_sjf_no_expulsivo(self) -> None:
        trabajos = [
            {"id": "A", "llegada": 0, "rafaga": 6},
            {"id": "B", "llegada": 1, "rafaga": 2},
            {"id": "C", "llegada": 2, "rafaga": 1},
        ]
        resultado = planificar("SJF", trabajos)
        self.assertEqual([segmento["id"] for segmento in resultado.datos["gantt"]], ["A", "C", "B"])
        espera = {fila["id"]: fila["espera"] for fila in resultado.datos["procesos"]}
        self.assertEqual(espera, {"A": 0, "C": 4, "B": 6})

    def test_prioridad_no_expulsiva(self) -> None:
        trabajos = [
            {"id": "A", "llegada": 0, "rafaga": 4, "prioridad": 2},
            {"id": "B", "llegada": 0, "rafaga": 2, "prioridad": 1},
        ]
        resultado = planificar("PRIORIDAD", trabajos)
        self.assertEqual(resultado.datos["gantt"][0]["id"], "B")
        espera = {fila["id"]: fila["espera"] for fila in resultado.datos["procesos"]}
        self.assertEqual(espera["A"], 2)
        self.assertEqual(espera["B"], 0)

    def test_rechaza_quantum_invalido(self) -> None:
        self.assertFalse(planificar("RR", TRABAJOS, quantum=0).ok)


if __name__ == "__main__":
    unittest.main()
