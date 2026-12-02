"""Misión 01, recuperación del sistema, y el progreso que sale de ella.

Las cifras de CPU y RAM pertenecen al enunciado didáctico. No son una medición
del equipo real ni del laboratorio de memoria de 100 MB.
"""

from __future__ import annotations

from src.modules.contracts import ResultadoOperacion
from src.preprocess import normalizar_texto

MISION_ID = "system-recovery"
XP_MISION = 120
PID_CAUSA = 310
PIDS_ESENCIALES = (100, 405)
PISTAS = (
    "Compara el consumo de CPU. El problema no está en el proceso que menos usa el procesador.",
    "Dos procesos son esenciales. Finalizarlos dejaría la computadora inutilizable, así que el culpable no es uno de ellos.",
    "Entre los procesos que no son esenciales, observa el que más CPU consume. La misión no te dice su nombre: tienes que decidirlo.",
)


def _escenario() -> list[dict[str, object]]:
    return [
        {"id": 100, "nombre": "Kernel", "cpu": 8, "ram_gb": 0.4, "esencial": True, "activo": True},
        {"id": 124, "nombre": "Navegador", "cpu": 18, "ram_gb": 1.2, "esencial": False, "activo": True},
        {"id": 208, "nombre": "Editor de código", "cpu": 9, "ram_gb": 0.8, "esencial": False, "activo": True},
        {"id": 310, "nombre": "Proceso sin control", "cpu": 58, "ram_gb": 4.6, "esencial": False, "activo": True},
        {"id": 405, "nombre": "Servicios del sistema", "cpu": 5, "ram_gb": 0.5, "esencial": True, "activo": True},
    ]


class MisionRecuperacion:
    """Escenario fijo de la demostración. Cada sesión tiene su propia instancia."""

    def __init__(self) -> None:
        self.estado = "AVAILABLE"
        self.pistas_usadas = 0
        self.errores = 0
        self.recompensa_entregada = False
        self.eventos: list[dict[str, object]] = []
        self._procesos = _escenario()

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de la misión.", self.datos())

    def iniciar(self) -> ResultadoOperacion:
        self.estado = "IN_PROGRESS"
        self.pistas_usadas = 0
        self.errores = 0
        self._procesos = _escenario()
        self._anotar("inicio", "La misión empezó con el escenario de CPU alta.")
        mensaje = "La computadora está lenta. Identifica la causa sin apagar lo esencial."
        if self.recompensa_entregada:
            mensaje += " Esta misión ya entregó su recompensa."
        return ResultadoOperacion.exito(mensaje, self.datos())

    def finalizar(self, proceso_id: int) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión antes de finalizar un proceso.", self.datos())
        if type(proceso_id) is not int:
            return ResultadoOperacion.error("El identificador del proceso debe ser un entero.", self.datos())
        proceso = next((item for item in self._procesos if item["id"] == proceso_id), None)
        if proceso is None or not proceso["activo"]:
            return ResultadoOperacion.error("Ese proceso no está activo.", self.datos())
        if proceso["esencial"]:
            self.errores += 1
            self._anotar("esencial", f"Se intentó finalizar el proceso esencial {proceso_id}.")
            return ResultadoOperacion.error(
                f"{proceso['nombre']} es esencial. Finalizarlo no recupera el sistema.",
                self.datos(),
            )
        proceso["activo"] = False
        self._anotar("finalizar", f"Se finalizó el proceso {proceso_id}.")
        if proceso_id == PID_CAUSA:
            mensaje = "El consumo de CPU bajó. Explica por qué elegiste ese proceso."
        else:
            self.errores += 1
            mensaje = "Ese proceso no era la causa principal. La CPU sigue alta."
        return ResultadoOperacion.exito(mensaje, self.datos())

    def pista(self) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión para pedir una pista.", self.datos())
        if self.pistas_usadas >= len(PISTAS):
            return ResultadoOperacion.exito("Ya no hay más pistas.", self.datos())
        texto = PISTAS[self.pistas_usadas]
        self.pistas_usadas += 1
        self._anotar("pista", texto)
        datos = self.datos()
        datos["pista"] = texto
        return ResultadoOperacion.exito(texto, datos)

    def evaluar(self, justificacion: str) -> ResultadoOperacion:
        if self.estado not in {"IN_PROGRESS", "COMPLETED"}:
            return ResultadoOperacion.error("Inicia la misión antes de evaluarla.", self.datos())
        if not isinstance(justificacion, str) or len(justificacion.strip()) < 20:
            return ResultadoOperacion.error(
                "Explica tu decisión en al menos una frase.",
                self.datos(),
            )
        accion = self._accion_correcta()
        rubrica = _rubrica(justificacion)
        datos = self.datos()
        datos["rubrica"] = rubrica
        datos["accion_correcta"] = accion
        if not accion or not rubrica["suficiente"]:
            self.errores += 1
            self._anotar("evaluacion", "La evaluación no alcanzó los criterios.")
            faltante = (
                "El proceso que más CPU consume sigue activo."
                if not accion
                else "La explicación todavía no cubre la causa, el proceso y la protección de lo esencial."
            )
            return ResultadoOperacion.error(faltante, self.datos() | {"rubrica": rubrica, "accion_correcta": accion})
        self.estado = "COMPLETED"
        nueva = not self.recompensa_entregada
        self.recompensa_entregada = True
        self._anotar("completada", "La misión cumplió la acción y la explicación.")
        datos = self.datos()
        datos["rubrica"] = rubrica
        datos["xp_otorgada"] = XP_MISION if nueva else 0
        datos["recomendacion"] = {
            "type": "REINFORCE_CONCEPT",
            "concept": "procesos",
            "origen": "reglas",
        }
        mensaje = "Recuperaste el sistema y justificaste la decisión."
        if not nueva:
            mensaje = "La misión sigue correcta. La recompensa no se vuelve a entregar."
        return ResultadoOperacion.exito(mensaje, datos)

    def datos(self) -> dict[str, object]:
        activos = [proceso for proceso in self._procesos if proceso["activo"]]
        return {
            "id": MISION_ID,
            "titulo": "Recuperación del sistema",
            "dificultad": "BEGINNER",
            "estado": self.estado,
            "escenario_didactico": True,
            "nota": (
                "CPU y RAM son cifras del enunciado para la misión. "
                "No miden este computador ni el laboratorio de 100 MB."
            ),
            "cpu": sum(int(proceso["cpu"]) for proceso in activos),
            "ram_capacidad_gb": 8,
            "ram_solicitada_gb": round(sum(float(proceso["ram_gb"]) for proceso in activos), 1),
            "procesos": [dict(proceso) for proceso in self._procesos],
            "pistas_usadas": self.pistas_usadas,
            "pistas_disponibles": len(PISTAS),
            "errores": self.errores,
            "recompensa_entregada": self.recompensa_entregada,
            "eventos": list(self.eventos),
            "informe": self._informe(),
        }

    def _accion_correcta(self) -> bool:
        causa = next(proceso for proceso in self._procesos if proceso["id"] == PID_CAUSA)
        esenciales = [proceso for proceso in self._procesos if proceso["id"] in PIDS_ESENCIALES]
        return (not causa["activo"]) and all(proceso["activo"] for proceso in esenciales)

    def _anotar(self, tipo: str, detalle: str) -> None:
        self.eventos.append({"tipo": tipo, "detalle": detalle})

    def _informe(self) -> str:
        activos = [proceso for proceso in self._procesos if proceso["activo"]]
        cpu = sum(int(proceso["cpu"]) for proceso in activos)
        return (
            f"Recuperación del sistema. Errores registrados: {self.errores}. "
            f"Pistas usadas: {self.pistas_usadas}. "
            f"CPU del enunciado que sigue activa: {cpu} %. "
            "La evaluación combina la acción sobre los procesos y la rúbrica de la explicación."
        )


def _rubrica(justificacion: str) -> dict[str, object]:
    """Criterios explícitos. La acción del simulador se evalúa aparte."""
    texto = normalizar_texto(justificacion)
    criterios = {
        "causa": any(pieza in texto for pieza in ("cpu", "rendimiento", "consumo", "lento", "procesador")),
        "proceso": any(pieza in texto for pieza in ("310", "sin control", "descontrolado")),
        "proteccion": any(
            pieza in texto
            for pieza in ("esencial", "kernel", "servicios", "no cerre", "no finalice", "protege", "proteger")
        ),
    }
    puntos = sum(criterios.values())
    return {
        "criterios": criterios,
        "puntos": puntos,
        "suficiente": puntos >= 2,
        "metodo": "rubrica_explicita",
    }


def nivel_de(xp: int) -> int:
    return 1 + max(xp, 0) // 100


def recomendar(mision: MisionRecuperacion, temas: list[str]) -> dict[str, str]:
    """Regla pedagógica. No es una predicción del clasificador."""
    if mision.estado == "AVAILABLE":
        return {"type": "START_NEXT_MISSION", "missionId": MISION_ID, "origen": "reglas"}
    if mision.estado == "IN_PROGRESS":
        return {"type": "REPEAT_MISSION", "missionId": MISION_ID, "origen": "reglas"}
    if temas:
        return {"type": "REINFORCE_CONCEPT", "concept": temas[0], "origen": "reglas"}
    return {"type": "PRACTICE_COMMAND", "origen": "reglas"}
