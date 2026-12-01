"""Laboratorio de una RAM ficticia de 100 MB, independiente de Streamlit.

Clase: ``LaboratorioMemoria``.
Métodos: ``asignar(proceso_id, megabytes)``, ``liberar(bloque_id)`` y ``consultar()``.
Cada uno devuelve ``ResultadoOperacion``. No usa la memoria real del equipo.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from src.modules.contracts import ResultadoOperacion


CAPACIDAD_MB = 100


@dataclass
class _Bloque:
    id: int
    proceso_id: int
    megabytes: int


@dataclass
class LaboratorioMemoria:
    """Asigna y libera bloques dentro de 100 MB ficticios."""

    _bloques: dict[int, _Bloque] = field(default_factory=dict)
    _siguiente_id: int = 1

    def asignar(self, proceso_id: int, megabytes: int) -> ResultadoOperacion:
        if type(proceso_id) is not int or proceso_id < 1:
            return ResultadoOperacion.error(
                "Indica un identificador de proceso entero y positivo.",
                self._datos(),
            )
        if type(megabytes) is not int or megabytes < 1:
            return ResultadoOperacion.error(
                "El tamaño del bloque debe ser un entero de 1 MB o más.",
                self._datos(),
            )
        if self._usado() + megabytes > CAPACIDAD_MB:
            return ResultadoOperacion.error(
                f"No hay espacio: quedan {self._libre()} MB libres.",
                self._datos(),
            )
        bloque = _Bloque(self._siguiente_id, proceso_id, megabytes)
        self._bloques[bloque.id] = bloque
        self._siguiente_id += 1
        return ResultadoOperacion.exito(
            f"Bloque {bloque.id} asignado al proceso {proceso_id} ({megabytes} MB).",
            self._datos(),
        )

    def liberar(self, bloque_id: int) -> ResultadoOperacion:
        if type(bloque_id) is not int or bloque_id < 1 or bloque_id not in self._bloques:
            return ResultadoOperacion.error(
                "No existe un bloque con ese identificador.",
                self._datos(),
            )
        megabytes = self._bloques.pop(bloque_id).megabytes
        return ResultadoOperacion.exito(
            f"Bloque {bloque_id} liberado ({megabytes} MB).",
            self._datos(),
        )

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de la memoria.", self._datos())

    def _usado(self) -> int:
        return sum(bloque.megabytes for bloque in self._bloques.values())

    def _libre(self) -> int:
        return CAPACIDAD_MB - self._usado()

    def _datos(self) -> dict[str, object]:
        datos = {
            "total_mb": CAPACIDAD_MB,
            "usado_mb": self._usado(),
            "libre_mb": self._libre(),
            "bloques": [
                {
                    "id": bloque.id,
                    "proceso_id": bloque.proceso_id,
                    "megabytes": bloque.megabytes,
                }
                for bloque in self._bloques.values()
            ],
        }
        json.dumps(datos)
        return datos
