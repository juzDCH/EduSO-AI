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


TIPOS = ("usuario", "sistema")


@dataclass
class _Proceso:
    id: int
    nombre: str
    estado: str
    cpu: int = 0
    memoria_mb: int = 0
    prioridad: int = 0
    tipo: str = "usuario"
    esencial: bool = False
    turnos: int = 0


@dataclass
class SimuladorProcesos:
    """Varios procesos con identificador estable, estado e historial."""

    _procesos: dict[int, _Proceso] = field(default_factory=dict)
    _historial: list[dict[str, str | int]] = field(default_factory=list)
    _siguiente_id: int = 1

    def crear(
        self,
        nombre: str,
        *,
        cpu: int = 0,
        memoria_mb: int = 0,
        prioridad: int = 0,
        tipo: str = "usuario",
        esencial: bool = False,
    ) -> ResultadoOperacion:
        if not isinstance(nombre, str) or not nombre.strip():
            return ResultadoOperacion.error("Escribe un nombre para el proceso.", self._datos())
        error = _validar_atributos(cpu, memoria_mb, prioridad, tipo, esencial)
        if error:
            return ResultadoOperacion.error(error, self._datos())
        proceso = _Proceso(
            self._siguiente_id,
            nombre.strip(),
            "Nuevo",
            cpu,
            memoria_mb,
            prioridad,
            tipo,
            esencial,
        )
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
        if destino == "Terminado" and proceso.esencial:
            return ResultadoOperacion.error(
                f"{proceso.nombre} es esencial. Finalizarlo no está permitido en este laboratorio.",
                self._datos(),
            )
        origen = proceso.estado
        proceso.estado = destino
        if destino == "Ejecutando":
            proceso.turnos += 1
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

    def pausar(self, proceso_id: int) -> ResultadoOperacion:
        return self.transicionar(proceso_id, "Esperando")

    def reanudar(self, proceso_id: int) -> ResultadoOperacion:
        return self.transicionar(proceso_id, "Listo")

    def cambiar_prioridad(self, proceso_id: int, prioridad: int) -> ResultadoOperacion:
        proceso = self._buscar(proceso_id)
        if isinstance(proceso, ResultadoOperacion):
            return proceso
        if type(prioridad) is not int or not 0 <= prioridad <= 9:
            return ResultadoOperacion.error("La prioridad es un entero de 0 a 9. Un número menor es más urgente.", self._datos())
        if proceso.estado == "Terminado":
            return ResultadoOperacion.error("Un proceso terminado ya no cambia de prioridad.", self._datos())
        anterior = proceso.prioridad
        proceso.prioridad = prioridad
        self._historial.append(
            {
                "proceso_id": proceso.id,
                "desde": proceso.estado,
                "hacia": proceso.estado,
                "explicacion": (
                    f"La prioridad pasó de {anterior} a {prioridad}. "
                    "El estado no cambia. Un número menor es más urgente."
                ),
            }
        )
        return ResultadoOperacion.exito("Prioridad actualizada.", self._datos())

    def inspeccionar(self, proceso_id: int) -> ResultadoOperacion:
        proceso = self._buscar(proceso_id)
        if isinstance(proceso, ResultadoOperacion):
            return proceso
        datos = self._datos()
        datos["proceso"] = _vista(proceso)
        return ResultadoOperacion.exito("Detalle del proceso.", datos)

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de los procesos.", self._datos())

    def _buscar(self, proceso_id: int) -> _Proceso | ResultadoOperacion:
        if type(proceso_id) is not int or proceso_id < 1:
            return ResultadoOperacion.error("El identificador del proceso no es válido.", self._datos())
        proceso = self._procesos.get(proceso_id)
        if proceso is None:
            return ResultadoOperacion.error("No existe un proceso con ese identificador.", self._datos())
        return proceso

    def _datos(self) -> dict[str, object]:
        datos = {
            "procesos": [_vista(proceso) for proceso in self._procesos.values()],
            "historial": list(self._historial),
            "nota": (
                "CPU, memoria, prioridad y turnos son valores didácticos de este simulador. "
                "No miden este computador."
            ),
        }
        json.dumps(datos)
        return datos


def _vista(proceso: _Proceso) -> dict[str, object]:
    return {
        "id": proceso.id,
        "nombre": proceso.nombre,
        "estado": proceso.estado,
        "cpu": proceso.cpu,
        "memoria_mb": proceso.memoria_mb,
        "prioridad": proceso.prioridad,
        "tipo": proceso.tipo,
        "esencial": proceso.esencial,
        "turnos": proceso.turnos,
    }


def _validar_atributos(cpu: int, memoria_mb: int, prioridad: int, tipo: str, esencial: bool) -> str:
    if type(cpu) is not int or not 0 <= cpu <= 100:
        return "La CPU didáctica es un entero entre 0 y 100."
    if type(memoria_mb) is not int or not 0 <= memoria_mb <= 100:
        return "La memoria didáctica es un entero entre 0 y 100 MB."
    if type(prioridad) is not int or not 0 <= prioridad <= 9:
        return "La prioridad es un entero de 0 a 9. Un número menor es más urgente."
    if tipo not in TIPOS:
        return "El tipo es usuario o sistema."
    if type(esencial) is not bool:
        return "Indica si el proceso es esencial con verdadero o falso."
    return ""
