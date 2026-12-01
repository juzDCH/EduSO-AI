"""Simulador de estados de procesos, independiente de Streamlit.

Clase: ``SimuladorProcesos``.
Métodos: ``crear(nombre)``, ``transicionar(proceso_id, destino)`` y ``consultar()``.
Cada uno devuelve ``ResultadoOperacion``. Los estados posibles están en ``ESTADOS``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from src.modules.contracts import ResultadoOperacion


ESTADOS = ("Nuevo", "Listo", "Ejecutando", "Esperando", "Terminado")
_TRANSICIONES = {
    "Nuevo": frozenset({"Listo"}),
    "Listo": frozenset({"Ejecutando"}),
    "Ejecutando": frozenset({"Esperando", "Terminado", "Listo"}),
    "Esperando": frozenset({"Listo"}),
    "Terminado": frozenset(),
}
_EXPLICACIONES = {
    ("Nuevo", "Listo"): "El sistema admitió el proceso: ya puede competir por la CPU.",
    ("Listo", "Ejecutando"): "El planificador le dio la CPU. El proceso está en ejecución.",
    ("Ejecutando", "Esperando"): "Dejó la CPU porque espera un recurso, por ejemplo una lectura de disco.",
    ("Ejecutando", "Terminado"): "El proceso terminó y libera la CPU.",
    ("Ejecutando", "Listo"): "Se le acabó el turno de CPU y vuelve a la cola de listos.",
    ("Esperando", "Listo"): "El recurso que esperaba ya está disponible. Vuelve a la cola de listos.",
}


@dataclass
class _Proceso:
    id: int
    nombre: str
    estado: str


@dataclass
class SimuladorProcesos:
    """Varios procesos con identificador estable, estado e historial."""

    _procesos: dict[int, _Proceso] = field(default_factory=dict)
    _historial: list[dict[str, str | int]] = field(default_factory=list)
    _siguiente_id: int = 1

    def crear(self, nombre: str) -> ResultadoOperacion:
        if not isinstance(nombre, str) or not nombre.strip():
            return ResultadoOperacion.error("Escribe un nombre para el proceso.", self._datos())
        proceso = _Proceso(self._siguiente_id, nombre.strip(), "Nuevo")
        self._procesos[proceso.id] = proceso
        self._siguiente_id += 1
        self._historial.append(
            {
                "proceso_id": proceso.id,
                "desde": "",
                "hacia": "Nuevo",
                "explicacion": "Se creó el proceso. Todavía no compite por la CPU.",
            }
        )
        return ResultadoOperacion.exito(
            f"Proceso {proceso.id} creado en estado Nuevo.",
            self._datos(),
        )

    def transicionar(self, proceso_id: int, destino: str) -> ResultadoOperacion:
        if type(proceso_id) is not int or proceso_id < 1:
            return ResultadoOperacion.error("El identificador del proceso no es válido.", self._datos())
        proceso = self._procesos.get(proceso_id)
        if proceso is None:
            return ResultadoOperacion.error("No existe un proceso con ese identificador.", self._datos())
        if destino not in ESTADOS:
            return ResultadoOperacion.error("Ese estado no forma parte del simulador.", self._datos())
        if destino not in _TRANSICIONES[proceso.estado]:
            return ResultadoOperacion.error(
                f"No se puede pasar de {proceso.estado} a {destino}.",
                self._datos(),
            )
        origen = proceso.estado
        proceso.estado = destino
        explicacion = _EXPLICACIONES[(origen, destino)]
        self._historial.append(
            {
                "proceso_id": proceso.id,
                "desde": origen,
                "hacia": destino,
                "explicacion": explicacion,
            }
        )
        return ResultadoOperacion.exito(explicacion, self._datos())

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de los procesos.", self._datos())

    def _datos(self) -> dict[str, object]:
        datos = {
            "procesos": [
                {"id": proceso.id, "nombre": proceso.nombre, "estado": proceso.estado}
                for proceso in self._procesos.values()
            ],
            "historial": list(self._historial),
        }
        json.dumps(datos)
        return datos
