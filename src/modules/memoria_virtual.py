"""Memoria virtual didáctica, separada de la RAM de 100 MB.

Seis páginas lógicas y cuatro marcos físicos. Si no hay marco libre, la página
más antigua pasa a un disco de intercambio también ficticio. No es un MMU real
ni usa el disco de esta computadora.
"""

from __future__ import annotations

import json

from src.modules.contracts import ResultadoOperacion


PAGINAS = 6
MARCOS = 4


class MemoriaVirtual:
    """Traducción conceptual página → marco, con fallos y FIFO."""

    def __init__(self) -> None:
        self._tabla: list[int | None] = [None] * PAGINAS
        self._marcos: list[int | None] = [None] * MARCOS
        self._disco: list[int | None] = [None] * PAGINAS
        self._orden: list[int] = []
        self.fallos = 0
        self.aciertos = 0
        self.intercambios = 0

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de la memoria virtual.", self._datos())

    def reiniciar(self) -> ResultadoOperacion:
        self.__init__()
        return ResultadoOperacion.exito("La memoria virtual volvió al estado inicial.", self._datos())

    def acceder(self, pagina: int) -> ResultadoOperacion:
        if type(pagina) is not int or not 0 <= pagina < PAGINAS:
            return ResultadoOperacion.error(
                f"La página debe ser un entero entre 0 y {PAGINAS - 1}.",
                self._datos(),
            )
        marco_actual = self._tabla[pagina]
        if marco_actual is not None:
            self.aciertos += 1
            return ResultadoOperacion.exito(
                f"Acierto: la página {pagina} ya está en el marco {marco_actual}.",
                self._datos(pagina, marco_actual),
            )

        self.fallos += 1
        venia_de_disco = self._quitar_disco(pagina)
        libre = next((indice for indice, ocupante in enumerate(self._marcos) if ocupante is None), None)
        expulsada: int | None = None
        if libre is None:
            libre = self._orden.pop(0)
            expulsada = self._marcos[libre]
            if expulsada is None:
                return ResultadoOperacion.error("El marco elegido no tenía una página.", self._datos())
            self._tabla[expulsada] = None
            self._poner_disco(expulsada)
            self.intercambios += 1
        self._marcos[libre] = pagina
        self._tabla[pagina] = libre
        self._orden.append(libre)
        if expulsada is None and not venia_de_disco:
            mensaje = f"Fallo de página: la página {pagina} entra en el marco {libre}."
        elif expulsada is None:
            mensaje = f"Fallo de página: la página {pagina} vuelve del intercambio al marco {libre}."
        else:
            origen = "del intercambio" if venia_de_disco else "por primera vez"
            mensaje = (
                f"Fallo de página: la página {pagina} entra {origen} en el marco {libre}. "
                f"La página {expulsada} pasa al disco de intercambio."
            )
        return ResultadoOperacion.exito(mensaje, self._datos(pagina, libre))

    def _quitar_disco(self, pagina: int) -> bool:
        for indice, ocupante in enumerate(self._disco):
            if ocupante == pagina:
                self._disco[indice] = None
                return True
        return False

    def _poner_disco(self, pagina: int) -> None:
        for indice, ocupante in enumerate(self._disco):
            if ocupante is None:
                self._disco[indice] = pagina
                return
        raise RuntimeError("El intercambio didáctico no tiene una ranura libre.")

    def _datos(self, pagina: int | None = None, marco: int | None = None) -> dict[str, object]:
        datos = {
            "nota": (
                "Modelo didáctico de páginas y marcos con reemplazo FIFO. "
                "No es la RAM de 100 MB, ni un MMU real, ni el disco de esta computadora."
            ),
            "politica": "FIFO",
            "paginas_totales": PAGINAS,
            "marcos_totales": MARCOS,
            "fallos": self.fallos,
            "aciertos": self.aciertos,
            "intercambios": self.intercambios,
            "tabla": [
                {
                    "pagina": numero,
                    "marco": self._tabla[numero],
                    "residente": self._tabla[numero] is not None,
                    "en_intercambio": numero in self._disco,
                }
                for numero in range(PAGINAS)
            ],
            "marcos": [
                {"marco": indice, "pagina": ocupante}
                for indice, ocupante in enumerate(self._marcos)
            ],
            "intercambio": [
                {"ranura": indice, "pagina": ocupante}
                for indice, ocupante in enumerate(self._disco)
                if ocupante is not None
            ],
            "traduccion": None if pagina is None else {"pagina": pagina, "marco": marco},
        }
        json.dumps(datos)
        return datos
