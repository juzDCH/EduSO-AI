"""Planificación didáctica. FCFS no expulsa; Round Robin reparte por quantum.

Supuestos comunes: el tiempo es entero, un empate de llegada se resuelve por
el orden en que se recibieron los procesos y no hay cambio de contexto extra.
"""

from __future__ import annotations

from collections import deque

from src.modules.contracts import ResultadoOperacion


def planificar(algoritmo: str, trabajos: list[dict[str, int]], quantum: int = 2) -> ResultadoOperacion:
    """Calcula Gantt, espera, retorno y respuesta para los mismos procesos."""
    if algoritmo not in {"FCFS", "RR", "SJF", "PRIORIDAD"}:
        return ResultadoOperacion.error("El simulador compara FCFS, SJF, Round Robin y prioridad.")
    if algoritmo == "RR" and (type(quantum) is not int or quantum < 1):
        return ResultadoOperacion.error("El quantum debe ser un entero de 1 o más.")
    procesos = _validar(trabajos)
    if isinstance(procesos, str):
        return ResultadoOperacion.error(procesos)
    if algoritmo == "FCFS":
        segmentos, primera = _fcfs(procesos)
        supuesto = "FCFS no expulsa al proceso que está en CPU."
    elif algoritmo == "SJF":
        segmentos, primera = _sjf(procesos)
        supuesto = "SJF no expulsivo elige, al quedar libre la CPU, el proceso listo de menor ráfaga."
    elif algoritmo == "PRIORIDAD":
        segmentos, primera = _prioridad(procesos)
        supuesto = "La prioridad no expulsiva usa números menores como más urgentes. Si no hay prioridad, vale 0."
    else:
        segmentos, primera = _round_robin(procesos, quantum)
        supuesto = "Round Robin expulsa al proceso cuando agota el quantum y lo pone al final de la cola."
    filas = _metricas(procesos, segmentos, primera)
    espera = sum(fila["espera"] for fila in filas) / len(filas)
    retorno = sum(fila["retorno"] for fila in filas) / len(filas)
    return ResultadoOperacion.exito(
        supuesto,
        {
            "algoritmo": algoritmo,
            "quantum": quantum if algoritmo == "RR" else None,
            "supuesto": supuesto,
            "gantt": segmentos,
            "procesos": filas,
            "espera_promedio": espera,
            "retorno_promedio": retorno,
        },
    )


def _validar(trabajos: list[dict[str, int]]) -> list[dict[str, int]] | str:
    if not isinstance(trabajos, list) or not trabajos:
        return "Agrega al menos un proceso."
    if len(trabajos) > 8:
        return "La comparación acepta hasta 8 procesos."
    vistos: set[str] = set()
    limpios = []
    for trabajo in trabajos:
        if not isinstance(trabajo, dict):
            return "Cada proceso necesita identificador, llegada y ráfaga."
        identificador = str(trabajo.get("id", "")).strip()
        llegada = trabajo.get("llegada")
        rafaga = trabajo.get("rafaga")
        if not identificador or identificador in vistos:
            return "Cada proceso necesita un identificador distinto."
        if type(llegada) is not int or llegada < 0 or type(rafaga) is not int or rafaga < 1:
            return "La llegada y la ráfaga deben ser enteros, y la ráfaga al menos 1."
        prioridad = trabajo.get("prioridad", 0)
        if type(prioridad) is not int:
            return "La prioridad debe ser un entero. Un número menor es más urgente."
        vistos.add(identificador)
        limpios.append({"id": identificador, "llegada": llegada, "rafaga": rafaga, "prioridad": prioridad})
    return limpios


def _fcfs(procesos: list[dict[str, int]]) -> tuple[list[dict[str, int | str]], dict[str, int]]:
    orden = sorted(enumerate(procesos), key=lambda item: (item[1]["llegada"], item[0]))
    reloj = 0
    segmentos = []
    primera: dict[str, int] = {}
    for _, proceso in orden:
        reloj = max(reloj, proceso["llegada"])
        primera[proceso["id"]] = reloj
        fin = reloj + proceso["rafaga"]
        segmentos.append({"id": proceso["id"], "inicio": reloj, "fin": fin})
        reloj = fin
    return segmentos, primera


def _sjf(procesos: list[dict[str, int]]) -> tuple[list[dict[str, int | str]], dict[str, int]]:
    return _no_expulsivo(procesos, clave=lambda proceso: (proceso["rafaga"], proceso["id"]))


def _prioridad(procesos: list[dict[str, int]]) -> tuple[list[dict[str, int | str]], dict[str, int]]:
    return _no_expulsivo(procesos, clave=lambda proceso: (proceso["prioridad"], proceso["id"]))


def _no_expulsivo(procesos, clave):
    pendientes = [dict(proceso) for proceso in procesos]
    reloj = 0
    segmentos = []
    primera: dict[str, int] = {}
    while pendientes:
        listos = [proceso for proceso in pendientes if proceso["llegada"] <= reloj]
        if not listos:
            reloj = min(proceso["llegada"] for proceso in pendientes)
            listos = [proceso for proceso in pendientes if proceso["llegada"] <= reloj]
        elegido = sorted(listos, key=clave)[0]
        pendientes.remove(elegido)
        primera[elegido["id"]] = reloj
        fin = reloj + elegido["rafaga"]
        segmentos.append({"id": elegido["id"], "inicio": reloj, "fin": fin})
        reloj = fin
    return segmentos, primera


def _round_robin(
    procesos: list[dict[str, int]], quantum: int
) -> tuple[list[dict[str, int | str]], dict[str, int]]:
    pendientes = sorted(enumerate(procesos), key=lambda item: (item[1]["llegada"], item[0]))
    restante = {proceso["id"]: proceso["rafaga"] for proceso in procesos}
    cola: deque[str] = deque()
    reloj = 0
    indice = 0
    segmentos: list[dict[str, int | str]] = []
    primera: dict[str, int] = {}

    def llegan(hasta: int) -> None:
        nonlocal indice
        while indice < len(pendientes) and pendientes[indice][1]["llegada"] <= hasta:
            cola.append(pendientes[indice][1]["id"])
            indice += 1

    llegan(pendientes[0][1]["llegada"])
    reloj = pendientes[0][1]["llegada"]
    while cola or indice < len(pendientes):
        if not cola:
            reloj = pendientes[indice][1]["llegada"]
            llegan(reloj)
        actual = cola.popleft()
        if actual not in primera:
            primera[actual] = reloj
        uso = min(quantum, restante[actual])
        inicio = reloj
        reloj += uso
        restante[actual] -= uso
        llegan(reloj)
        if restante[actual] > 0:
            cola.append(actual)
        if segmentos and segmentos[-1]["id"] == actual and segmentos[-1]["fin"] == inicio:
            segmentos[-1]["fin"] = reloj
        else:
            segmentos.append({"id": actual, "inicio": inicio, "fin": reloj})
    return segmentos, primera


def _metricas(
    procesos: list[dict[str, int]],
    segmentos: list[dict[str, int | str]],
    primera: dict[str, int],
) -> list[dict[str, int | str]]:
    fin = {str(segmento["id"]): int(segmento["fin"]) for segmento in segmentos}
    filas = []
    for proceso in procesos:
        retorno = fin[proceso["id"]] - proceso["llegada"]
        filas.append(
            {
                "id": proceso["id"],
                "espera": retorno - proceso["rafaga"],
                "retorno": retorno,
                "respuesta": primera[proceso["id"]] - proceso["llegada"],
            }
        )
    return filas
