"""Pruebas del banco de preguntas, la evaluación y el puntaje."""

import json
import unittest

from src.knowledge_base import listar_intenciones
from src.modules.quizzes import BANCO_PREGUNTAS, SesionRetos


class PruebasRetos(unittest.TestCase):
    def setUp(self) -> None:
        self.sesion = SesionRetos()

    def test_banco_cubre_los_temas_del_tutor(self) -> None:
        self.assertEqual({pregunta.tema for pregunta in BANCO_PREGUNTAS}, set(listar_intenciones()))
        self.assertEqual(len({pregunta.id for pregunta in BANCO_PREGUNTAS}), len(BANCO_PREGUNTAS))
        for pregunta in BANCO_PREGUNTAS:
            with self.subTest(pregunta=pregunta.id):
                self.assertIn(pregunta.correcta, range(len(pregunta.opciones)))
                self.assertEqual(len(set(pregunta.opciones)), len(pregunta.opciones))
                self.assertTrue(pregunta.explicacion)

    def test_evaluacion_entrega_explicacion_y_puntaje(self) -> None:
        primera, segunda = BANCO_PREGUNTAS[:2]
        resultado = self.sesion.siguiente_pregunta()
        self.assertEqual(resultado, self.sesion.siguiente_pregunta())
        self.assertEqual(set(resultado.datos["pregunta"]), {"id", "tema", "enunciado", "opciones"})
        correcta = self.sesion.responder(primera.id, primera.correcta)
        incorrecta = self.sesion.responder(segunda.id, (segunda.correcta + 1) % len(segunda.opciones))
        self.assertTrue(correcta.ok)
        self.assertTrue(correcta.datos["acierto"])
        self.assertEqual(correcta.datos["explicacion"], primera.explicacion)
        self.assertTrue(incorrecta.ok)
        self.assertFalse(incorrecta.datos["acierto"])
        self.assertEqual(incorrecta.datos["opcion_correcta"], segunda.correcta)
        self.assertEqual(incorrecta.datos["explicacion"], segunda.explicacion)
        self.assertEqual(incorrecta.datos["puntaje"], 1)
        self.assertEqual(incorrecta.datos["temas_a_reforzar"], [segunda.tema])
        json.dumps(incorrecta.a_dict())

    def test_rechaza_entradas_invalidas_y_respuestas_repetidas(self) -> None:
        primera = BANCO_PREGUNTAS[0]
        self.assertFalse(self.sesion.responder("inexistente", 0).ok)
        for opcion in (-1, len(primera.opciones), True, "1"):
            with self.subTest(opcion=opcion):
                self.assertFalse(self.sesion.responder(primera.id, opcion).ok)
        self.assertEqual(self.sesion.resumen().datos["respondidas"], 0)
        self.assertTrue(self.sesion.responder(primera.id, primera.correcta).ok)
        self.assertFalse(self.sesion.responder(primera.id, primera.correcta).ok)
        self.assertEqual(self.sesion.resumen().datos["puntaje"], 1)

    def test_finaliza_con_resumen_y_sesiones_independientes(self) -> None:
        for pregunta in BANCO_PREGUNTAS:
            resultado = self.sesion.responder(pregunta.id, (pregunta.correcta + 1) % len(pregunta.opciones))
            self.assertTrue(resultado.ok)
        resumen = self.sesion.siguiente_pregunta().datos
        self.assertTrue(resumen["finalizado"])
        self.assertEqual(resumen["respondidas"], len(BANCO_PREGUNTAS))
        self.assertEqual(resumen["puntaje"], 0)
        self.assertEqual(resumen["temas_a_reforzar"], listar_intenciones())
        self.assertFalse(self.sesion.responder(BANCO_PREGUNTAS[-1].id, 0).ok)
        self.assertEqual(SesionRetos().resumen().datos["respondidas"], 0)
