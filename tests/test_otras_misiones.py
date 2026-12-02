"""Misiones 02 a 05: la acción del simulador decide, y la XP no se repite."""

from __future__ import annotations

import platform

platform._wmi = None

import unittest

from src.modules.otras_misiones import (
    MisionMemoria,
    MisionPlanificacion,
    MisionProcesos,
    MisionTerminal,
)


class PruebasMisionesExtra(unittest.TestCase):
    def test_memoria_protege_el_bloque_esencial(self) -> None:
        mision = MisionMemoria()
        mision.iniciar()
        esencial = next(bloque for bloque in mision.datos()["laboratorio"]["bloques"] if bloque["proceso_id"] == 1)
        self.assertFalse(mision.actuar("liberar", {"bloqueId": esencial["id"]}).ok)
        grande = next(bloque for bloque in mision.datos()["laboratorio"]["bloques"] if bloque["proceso_id"] == 2)
        self.assertTrue(mision.actuar("liberar", {"bloqueId": grande["id"]}).ok)
        self.assertFalse(mision.evaluar("liberé memoria").ok)
        evaluacion = mision.evaluar("Liberé el bloque grande y conservé el esencial para no dejar la memoria sin el proceso básico.")
        self.assertTrue(evaluacion.ok)
        self.assertEqual(evaluacion.datos["xp_otorgada"], 80)
        self.assertEqual(mision.evaluar("Liberé el bloque grande y conservé el esencial para no dejar la memoria sin el proceso básico.").datos["xp_otorgada"], 0)

    def test_procesos_exige_transiciones_validas(self) -> None:
        mision = MisionProcesos()
        mision.iniciar()
        self.assertFalse(mision.actuar("transicionar", {"procesoId": 1, "destino": "Ejecutando"}).ok)
        self.assertTrue(mision.actuar("transicionar", {"procesoId": 1, "destino": "Listo"}).ok)
        self.assertTrue(mision.actuar("transicionar", {"procesoId": 1, "destino": "Ejecutando"}).ok)
        self.assertTrue(mision.actuar("transicionar", {"procesoId": 2, "destino": "Listo"}).ok)
        evaluacion = mision.evaluar("El navegador quedó en estado ejecutando y la descarga sigue listo.")
        self.assertTrue(evaluacion.ok)

    def test_planificacion_pide_round_robin(self) -> None:
        mision = MisionPlanificacion()
        mision.iniciar()
        self.assertTrue(mision.actuar("elegir", {"algoritmo": "FCFS", "quantum": 2}).ok)
        self.assertFalse(mision.evaluar("Elegí round robin con quantum 2 porque la CPU se reparte.").ok)
        self.assertTrue(mision.actuar("elegir", {"algoritmo": "RR", "quantum": 2}).ok)
        self.assertTrue(mision.evaluar("Elegí round robin con quantum 2 porque la CPU se reparte.").ok)

    def test_terminal_comprueba_el_archivo(self) -> None:
        mision = MisionTerminal()
        mision.iniciar()
        self.assertTrue(mision.actuar("comando", {"linea": "mkdir practicas"}).ok)
        self.assertTrue(mision.actuar("comando", {"linea": "touch practicas/notas.txt"}).ok)
        evaluacion = mision.evaluar("Use mkdir para la carpeta y touch para crear el archivo dentro.")
        self.assertTrue(evaluacion.ok)
