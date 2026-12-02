"""Misiones 02 a 05. Cada una usa un simulador real y entrega XP una sola vez."""

from __future__ import annotations

from src.modules.contracts import ResultadoOperacion
from src.modules.memory import LaboratorioMemoria
from src.modules.processes import SimuladorProcesos
from src.modules.scheduling import planificar
from src.modules.terminal import TerminalSimulada
from src.preprocess import normalizar_texto

XP_MISION_CORTA = 80


class _Mision:
    identificador = ""
    titulo = ""
    enunciado = ""
    palabras = ("",)
    pistas_texto: tuple[str, ...] = ()

    def __init__(self) -> None:
        self.estado = "AVAILABLE"
        self.recompensa_entregada = False
        self.errores = 0
        self.pistas_usadas = 0
        self.eventos: list[dict[str, str]] = []
        self._preparar()

    def consultar(self) -> ResultadoOperacion:
        return ResultadoOperacion.exito("Estado de la misión.", self.datos())

    def iniciar(self) -> ResultadoOperacion:
        self.estado = "IN_PROGRESS"
        self.errores = 0
        self.pistas_usadas = 0
        self._preparar()
        mensaje = self.enunciado
        if self.recompensa_entregada:
            mensaje += " Esta misión ya entregó su recompensa."
        return ResultadoOperacion.exito(mensaje, self.datos())

    def pista(self) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión para pedir una pista.", self.datos())
        if self.pistas_usadas >= len(self.pistas_texto):
            return ResultadoOperacion.exito("Ya no hay más pistas.", self.datos())
        texto = self.pistas_texto[self.pistas_usadas]
        self.pistas_usadas += 1
        self.eventos.append({"tipo": "pista", "detalle": texto})
        datos = self.datos()
        datos["pista"] = texto
        return ResultadoOperacion.exito(texto, datos)

    def evaluar(self, justificacion: str) -> ResultadoOperacion:
        if self.estado not in {"IN_PROGRESS", "COMPLETED"}:
            return ResultadoOperacion.error("Inicia la misión antes de evaluarla.", self.datos())
        if not isinstance(justificacion, str) or len(justificacion.strip()) < 20:
            return ResultadoOperacion.error("Explica tu decisión en al menos una frase.", self.datos())
        rubrica = _rubrica_de(justificacion, self.palabras)
        logrado = self._logrado()
        if not logrado or not rubrica["suficiente"]:
            self.errores += 1
            self.eventos.append({"tipo": "evaluacion", "detalle": "La evaluación no alcanzó los criterios."})
            return ResultadoOperacion.error(self._faltante(logrado), self.datos() | {"rubrica": rubrica})
        self.estado = "COMPLETED"
        nueva = not self.recompensa_entregada
        self.recompensa_entregada = True
        self.eventos.append({"tipo": "completada", "detalle": "La acción y la explicación cumplieron la misión."})
        datos = self.datos()
        datos["rubrica"] = rubrica
        datos["xp_otorgada"] = XP_MISION_CORTA if nueva else 0
        datos["informe"] = self._informe()
        datos["recomendacion"] = {"type": "REVIEW_EXPLANATION", "origen": "reglas"}
        mensaje = "Misión completada." if nueva else "La misión sigue correcta. La recompensa no se vuelve a entregar."
        return ResultadoOperacion.exito(mensaje, datos)

    def actuar(self, accion: str, payload: dict) -> ResultadoOperacion:
        raise NotImplementedError

    def datos(self) -> dict:
        raise NotImplementedError

    def _preparar(self) -> None:
        return None

    def _logrado(self) -> bool:
        return False

    def _faltante(self, logrado: bool) -> str:
        if not logrado:
            return "La acción todavía no cumple el objetivo."
        return "La explicación todavía no cubre los conceptos de la misión."

    def _informe(self) -> str:
        return (
            f"{self.titulo}. Errores registrados: {self.errores}. "
            f"Pistas usadas: {self.pistas_usadas}. "
            "La recompensa mira la acción del simulador y una rúbrica explícita, no solo palabras sueltas."
        )

    def _base(self) -> dict:
        return {
            "id": self.identificador,
            "titulo": self.titulo,
            "enunciado": self.enunciado,
            "dificultad": "BEGINNER",
            "estado": self.estado,
            "errores": self.errores,
            "pistas_usadas": self.pistas_usadas,
            "pistas_disponibles": len(self.pistas_texto),
            "recompensa_entregada": self.recompensa_entregada,
            "eventos": list(self.eventos),
        }


def _rubrica_de(justificacion: str, palabras: tuple[str, ...]) -> dict:
    texto = normalizar_texto(justificacion)
    criterios = {palabra: palabra in texto for palabra in palabras}
    puntos = sum(criterios.values())
    return {"criterios": criterios, "puntos": puntos, "suficiente": puntos >= min(2, len(palabras)), "metodo": "rubrica_explicita"}


class MisionMemoria(_Mision):
    identificador = "memory-crisis"
    titulo = "Crisis de memoria"
    enunciado = "La RAM didáctica de 100 MB está casi llena. Libera el bloque grande y conserva el bloque del proceso esencial."
    palabras = ("memoria", "bloque", "esencial")
    pistas_texto = (
        "Mira cuántos MB ocupa cada bloque. No hace falta liberarlos todos.",
        "El bloque del proceso 1 es esencial. Liberarlo no resuelve la misión.",
        "El bloque grande pertenece al proceso 2. La misión no te dice su número.",
    )

    def _preparar(self) -> None:
        self.lab = LaboratorioMemoria()
        self.lab.asignar(1, 20)
        self.lab.asignar(2, 70)

    def actuar(self, accion: str, payload: dict) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión antes de actuar.", self.datos())
        if accion != "liberar":
            return ResultadoOperacion.error("En esta misión se liberan bloques.", self.datos())
        bloque_id = payload.get("bloqueId")
        if type(bloque_id) is not int:
            return ResultadoOperacion.error("Indica el bloque que quieres liberar.", self.datos())
        bloque = next((item for item in self.lab.consultar().datos["bloques"] if item["id"] == bloque_id), None)
        if bloque is not None and bloque["proceso_id"] == 1:
            self.errores += 1
            self.eventos.append({"tipo": "esencial", "detalle": "Se intentó liberar la memoria del proceso esencial."})
            return ResultadoOperacion.error("Ese bloque pertenece al proceso esencial.", self.datos())
        resultado = self.lab.liberar(bloque_id)
        self.eventos.append({"tipo": "liberar", "detalle": resultado.mensaje})
        if not resultado.ok:
            self.errores += 1
            return ResultadoOperacion.error(resultado.mensaje, self.datos())
        return ResultadoOperacion.exito(resultado.mensaje, self.datos())

    def _logrado(self) -> bool:
        datos = self.lab.consultar().datos
        procesos = {bloque["proceso_id"] for bloque in datos["bloques"]}
        return 1 in procesos and 2 not in procesos and datos["libre_mb"] >= 60

    def datos(self) -> dict:
        datos = self._base()
        datos["tipo"] = "memoria"
        datos["laboratorio"] = self.lab.consultar().datos
        datos["nota"] = "Esta RAM es el laboratorio de 100 MB, un modelo didáctico."
        return datos


class MisionProcesos(_Mision):
    identificador = "process-control"
    titulo = "Control de procesos"
    enunciado = "Lleva el navegador a Ejecutando y deja la descarga en Listo. Las transiciones ilegales no cambian el estado."
    palabras = ("estado", "ejecutando", "listo")
    pistas_texto = (
        "Un proceso nuevo no puede pasar directo a Ejecutando.",
        "Listo es el estado en el que el proceso ya puede competir por la CPU.",
        "Solo el navegador debe llegar a Ejecutando. La descarga se queda lista.",
    )

    def _preparar(self) -> None:
        self.sim = SimuladorProcesos()
        self.sim.crear("navegador")
        self.sim.crear("descarga")

    def actuar(self, accion: str, payload: dict) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión antes de actuar.", self.datos())
        if accion != "transicionar":
            return ResultadoOperacion.error("En esta misión se cambian estados.", self.datos())
        proceso_id = payload.get("procesoId")
        destino = payload.get("destino")
        if type(proceso_id) is not int or not isinstance(destino, str):
            return ResultadoOperacion.error("Indica el proceso y el estado destino.", self.datos())
        resultado = self.sim.transicionar(proceso_id, destino)
        if not resultado.ok:
            self.errores += 1
        self.eventos.append({"tipo": "transicion", "detalle": resultado.mensaje})
        datos = self.datos()
        return ResultadoOperacion.exito(resultado.mensaje, datos) if resultado.ok else ResultadoOperacion.error(resultado.mensaje, datos)

    def _logrado(self) -> bool:
        estados = {proceso["id"]: proceso["estado"] for proceso in self.sim.consultar().datos["procesos"]}
        return estados.get(1) == "Ejecutando" and estados.get(2) == "Listo"

    def datos(self) -> dict:
        datos = self._base()
        datos["tipo"] = "procesos"
        datos["laboratorio"] = self.sim.consultar().datos
        datos["estados"] = ["Nuevo", "Listo", "Ejecutando", "Esperando", "Terminado"]
        return datos


class MisionPlanificacion(_Mision):
    identificador = "cpu-scheduler"
    titulo = "Planificador de CPU"
    enunciado = "A llega en 0 con ráfaga 4 y B llega en 0 con ráfaga 3. Nadie debe usar la CPU más de 2 unidades seguidas. Elige el algoritmo y el quantum."
    palabras = ("quantum", "round", "robin")
    pistas_texto = (
        "FCFS dejaría a A en CPU hasta terminar su ráfaga.",
        "El límite de 2 unidades seguidas es un quantum.",
        "Compara la espera de A. En el algoritmo pedido, A espera 2.",
    )

    def _preparar(self) -> None:
        self.trabajos = [{"id": "A", "llegada": 0, "rafaga": 4}, {"id": "B", "llegada": 0, "rafaga": 3}]
        self.ultimo = None

    def actuar(self, accion: str, payload: dict) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión antes de actuar.", self.datos())
        if accion != "elegir":
            return ResultadoOperacion.error("Elige un algoritmo para este escenario.", self.datos())
        algoritmo = str(payload.get("algoritmo", ""))
        quantum = payload.get("quantum", 2)
        if type(quantum) is not int:
            return ResultadoOperacion.error("El quantum debe ser un entero.", self.datos())
        resultado = planificar(algoritmo, self.trabajos, quantum)
        self.ultimo = None if not resultado.ok else {"algoritmo": algoritmo, "quantum": quantum, "plan": resultado.datos}
        if not resultado.ok:
            self.errores += 1
        self.eventos.append({"tipo": "algoritmo", "detalle": resultado.mensaje})
        datos = self.datos()
        return ResultadoOperacion.exito(resultado.mensaje, datos) if resultado.ok else ResultadoOperacion.error(resultado.mensaje, datos)

    def _logrado(self) -> bool:
        return bool(self.ultimo) and self.ultimo["algoritmo"] == "RR" and self.ultimo["quantum"] == 2

    def datos(self) -> dict:
        datos = self._base()
        datos["tipo"] = "planificacion"
        datos["trabajos"] = self.trabajos
        datos["ultimo"] = self.ultimo
        datos["nota"] = "Los tiempos son del escenario. No son una medición del procesador real."
        return datos


class MisionTerminal(_Mision):
    identificador = "terminal-operator"
    titulo = "Operador de terminal"
    enunciado = "Dentro de /home/estudiante crea la carpeta practicas y, dentro de ella, el archivo notas.txt."
    palabras = ("mkdir", "touch", "archivo")
    pistas_texto = (
        "pwd te muestra dónde estás. El trabajo empieza en tu carpeta de inicio.",
        "Una carpeta nueva se crea con un comando y el archivo con otro.",
        "El archivo debe quedar dentro de practicas, no al lado.",
    )

    def _preparar(self) -> None:
        self.terminal = TerminalSimulada()

    def actuar(self, accion: str, payload: dict) -> ResultadoOperacion:
        if self.estado != "IN_PROGRESS":
            return ResultadoOperacion.error("Inicia la misión antes de actuar.", self.datos())
        if accion != "comando":
            return ResultadoOperacion.error("Escribe un comando de la terminal virtual.", self.datos())
        linea = payload.get("linea")
        if not isinstance(linea, str):
            return ResultadoOperacion.error("Escribe el comando.", self.datos())
        resultado = self.terminal.ejecutar(linea)
        if not resultado.ok:
            self.errores += 1
        self.eventos.append({"tipo": "comando", "detalle": linea.strip()})
        datos = self.datos()
        datos["salida"] = resultado.datos.get("salida", "")
        datos["ruta_actual"] = resultado.datos.get("ruta_actual", "")
        return ResultadoOperacion.exito(resultado.mensaje, datos) if resultado.ok else ResultadoOperacion.error(resultado.mensaje, datos)

    def _logrado(self) -> bool:
        listado = self.terminal.ejecutar("ls /home/estudiante/practicas")
        return listado.ok and "notas.txt" in listado.datos.get("salida", "")

    def datos(self) -> dict:
        datos = self._base()
        datos["tipo"] = "terminal"
        datos["ruta_actual"] = self.terminal.ejecutar("pwd").datos.get("salida", "")
        return datos


CATALOGO = (MisionMemoria, MisionProcesos, MisionPlanificacion, MisionTerminal)
