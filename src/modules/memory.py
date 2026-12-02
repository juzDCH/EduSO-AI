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
    inicio_mb: int


@dataclass
class LaboratorioMemoria:
    """Asigna por primer hueco suficiente dentro de 100 MB ficticios."""

    _bloques: dict[int, _Bloque] = field(default_factory=dict)
    _siguiente_id: int = 1
    _huecos: list[tuple[int, int]] = field(default_factory=lambda: [(0, CAPACIDAD_MB)])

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
        indice = next((posicion for posicion, (_, tamano) in enumerate(self._huecos) if tamano >= megabytes), None)
        if indice is None:
            mayor = max((tamano for _, tamano in self._huecos), default=0)
            if self._libre() >= megabytes:
                mensaje = (
                    f"Hay {self._libre()} MB libres, pero el hueco mayor es de {mayor} MB. "
                    "Eso es fragmentación externa de este modelo."
                )
            else:
                mensaje = f"No hay espacio: quedan {self._libre()} MB libres."
            return ResultadoOperacion.error(mensaje, self._datos())
        inicio, tamano = self._huecos.pop(indice)
        if tamano > megabytes:
            self._huecos.insert(indice, (inicio + megabytes, tamano - megabytes))
        bloque = _Bloque(self._siguiente_id, proceso_id, megabytes, inicio)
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
        bloque = self._bloques.pop(bloque_id)
        self._huecos.append((bloque.inicio_mb, bloque.megabytes))
        self._fusionar()
        return ResultadoOperacion.exito(
            f"Bloque {bloque_id} liberado ({bloque.megabytes} MB).",
            self._datos(),
        )

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de la memoria.", self._datos())

    def _usado(self) -> int:
        return sum(bloque.megabytes for bloque in self._bloques.values())

    def _libre(self) -> int:
        return CAPACIDAD_MB - self._usado()

    def _fusionar(self) -> None:
        ordenados = sorted(self._huecos)
        fusionados: list[tuple[int, int]] = []
        for inicio, tamano in ordenados:
            if fusionados and fusionados[-1][0] + fusionados[-1][1] == inicio:
                previo = fusionados[-1]
                fusionados[-1] = (previo[0], previo[1] + tamano)
            else:
                fusionados.append((inicio, tamano))
        self._huecos = fusionados

    def _datos(self) -> dict[str, object]:
        usado = self._usado()
        datos = {
            "total_mb": CAPACIDAD_MB,
            "usado_mb": usado,
            "libre_mb": self._libre(),
            "presion": usado >= int(CAPACIDAD_MB * 0.9),
            "modelo": "primer_hueco",
            "bloques": [
                {
                    "id": bloque.id,
                    "proceso_id": bloque.proceso_id,
                    "megabytes": bloque.megabytes,
                    "inicio_mb": bloque.inicio_mb,
                }
                for bloque in sorted(self._bloques.values(), key=lambda item: item.inicio_mb)
            ],
            "huecos": [
                {"inicio_mb": inicio, "megabytes": tamano}
                for inicio, tamano in self._huecos
            ],
        }
        json.dumps(datos)
        return datos
