"""La misión se gana con la acción correcta y una explicación, una sola vez."""

from __future__ import annotations

import unittest

from src.modules.misiones import MisionRecuperacion, nivel_de, recomendar


class PruebasMision(unittest.TestCase):
    def test_no_finaliza_un_proceso_esencial(self) -> None:
        mision = MisionRecuperacion()
        mision.iniciar()
        resultado = mision.finalizar(100)
        self.assertFalse(resultado.ok)
        self.assertEqual(resultado.datos["errores"], 1)
        kernel = next(item for item in resultado.datos["procesos"] if item["id"] == 100)
        self.assertTrue(kernel["activo"])

    def test_un_proceso_inocente_no_completa_la_mision(self) -> None:
        mision = MisionRecuperacion()
        mision.iniciar()
        mision.finalizar(124)
        evaluacion = mision.evaluar(
            "Finalicé el navegador porque la CPU estaba alta y protegí el kernel esencial."
        )
        self.assertFalse(evaluacion.ok)
        self.assertEqual(mision.estado, "IN_PROGRESS")
        self.assertFalse(mision.recompensa_entregada)

    def test_la_recompensa_se_entrega_una_vez(self) -> None:
        mision = MisionRecuperacion()
        mision.iniciar()
        mision.finalizar(310)
        texto = "Finalicé el 310, el proceso sin control, porque tenía el mayor consumo de CPU y protegí el kernel esencial."
        primera = mision.evaluar(texto)
        self.assertTrue(primera.ok)
        self.assertEqual(primera.datos["xp_otorgada"], 120)
        self.assertEqual(primera.datos["cpu"], 40)
        self.assertEqual(primera.datos["ram_solicitada_gb"], 2.9)
        self.assertEqual(mision.estado, "COMPLETED")
        mision.iniciar()
        mision.finalizar(310)
        segunda = mision.evaluar(texto)
        self.assertTrue(segunda.ok)
        self.assertEqual(segunda.datos["xp_otorgada"], 0)

    def test_las_pistas_avanzan_sin_repetir_la_ultima(self) -> None:
        mision = MisionRecuperacion()
        mision.iniciar()
        primera = mision.pista()
        segunda = mision.pista()
        self.assertNotEqual(primera.datos["pista"], segunda.datos["pista"])
        self.assertEqual(mision.pistas_usadas, 2)

    def test_la_recomendacion_no_se_presenta_como_modelo(self) -> None:
        mision = MisionRecuperacion()
        self.assertEqual(recomendar(mision, [])["origen"], "reglas")
        self.assertEqual(nivel_de(0), 1)
        self.assertEqual(nivel_de(120), 2)


if __name__ == "__main__":
    unittest.main()
