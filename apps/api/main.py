"""API REST de EduSO AI.

Envuelve el tutor, los simuladores y los retos que ya viven en ``src``.
No reimplementa clasificación, transiciones ni comandos.
"""

from __future__ import annotations

import platform

platform._wmi = None

import base64
import csv
import json
import re
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

from src.almacen import abrir, describir as describir_almacen
from src.knowledge_base import obtener_contenido
from src.lecciones import COMPLEMENTO, GLOSARIO, NUEVAS, ORDEN
from src.modules.catalog import listar_modulos
from src.modules.memory import LaboratorioMemoria
from src.modules.memoria_virtual import MemoriaVirtual
from src.modules.misiones import MISION_ID, XP_MISION, MisionRecuperacion, nivel_de, recomendar
from src.modules.otras_misiones import CATALOGO, XP_MISION_CORTA
from src.modules.processes import ESTADOS, SimuladorProcesos
from src.modules.quizzes import SesionRetos
from src.modules.scheduling import planificar
from src.modules.terminal import TerminalSimulada
from src.preprocess import normalizar_texto
from src.services.tutor import PreguntaInvalidaError, ServicioTutor

RAIZ = Path(__file__).resolve().parents[2]
ARCHIVO_METRICAS = RAIZ / "reports" / "metricas.json"
ARCHIVO_MATRIZ = RAIZ / "reports" / "matriz_confusion.csv"
ARCHIVO_MUESTRA = RAIZ / "reports" / "muestra_preprocesamiento.csv"
SESION_VALIDA = re.compile(r"^[A-Za-z0-9-]{8,64}$")
ORIGENES = [
    "http://127.0.0.1:3000",
    "http://localhost:3000",
]

DESCRIPCIONES_TEMA = {
    "procesos": "Descubre qué ocurre cuando abres una aplicación.",
    "memoria": "Aprende cómo se usa y se libera la RAM.",
    "kernel": "Conoce quién coordina el hardware y los programas.",
    "comandos": "Practica instrucciones básicas de la terminal.",
    "archivos": "Aprende a organizar archivos y carpetas.",
}
PREGUNTAS_EJEMPLO = {
    "procesos": "¿Qué es un proceso?",
    "memoria": "¿Para qué sirve la memoria RAM?",
    "kernel": "¿Qué hace el kernel?",
    "comandos": "¿Qué hace el comando pwd?",
    "archivos": "¿Cómo creo una carpeta en Linux?",
}

app = FastAPI(
    title="EduSO AI",
    version="1.2.0",
    description="Laboratorio educativo de Sistemas Operativos. El modelo clasifica; no genera texto.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Session-Id"],
)

_tutor: ServicioTutor | None = None
_red_neuronal: Any = None
_sesiones: dict[str, dict[str, Any]] = {}


class PreguntaEntrada(BaseModel):
    pregunta: str = Field(max_length=500)


class ProcesoEntrada(BaseModel):
    nombre: str = Field(max_length=80)
    cpu: int = Field(default=0, ge=0, le=100)
    memoria_mb: int = Field(default=0, ge=0, le=100)
    prioridad: int = Field(default=0, ge=0, le=9)
    tipo: str = Field(default="usuario", max_length=20)
    esencial: bool = False


class PrioridadEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    proceso_id: int = Field(alias="procesoId")
    prioridad: int


class TransicionEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    proceso_id: int = Field(alias="procesoId")
    destino: str = Field(max_length=40)


class AsignacionEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    proceso_id: int = Field(alias="procesoId")
    megabytes: int


class LiberacionEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    bloque_id: int = Field(alias="bloqueId")


class PaginaEntrada(BaseModel):
    pagina: int


class ComandoEntrada(BaseModel):
    linea: str = Field(max_length=200)


class RespuestaEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    pregunta_id: str = Field(alias="preguntaId", max_length=40)
    opcion: int


class ProcesoMisionEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    proceso_id: int = Field(alias="procesoId")


class JustificacionEntrada(BaseModel):
    justificacion: str = Field(max_length=1000)


class TrabajoEntrada(BaseModel):
    id: str = Field(max_length=20)
    llegada: int
    rafaga: int
    prioridad: int = 0


class PlanEntrada(BaseModel):
    algoritmo: str = Field(max_length=16)
    quantum: int = 2
    trabajos: list[TrabajoEntrada]


class AccionEntrada(BaseModel):
    accion: str = Field(max_length=40)
    payload: dict[str, Any] = Field(default_factory=dict)


class LoginEntrada(BaseModel):
    usuario: str = Field(max_length=40)
    clave: str = Field(max_length=80)


def _tutor_compartido() -> ServicioTutor:
    global _tutor
    if _tutor is None:
        _tutor = ServicioTutor()
    return _tutor


def _sesion(x_session_id: str | None) -> dict[str, Any]:
    if x_session_id is None or SESION_VALIDA.fullmatch(x_session_id) is None:
        raise HTTPException(
            status_code=400,
            detail="Falta un identificador de sesión válido.",
        )
    if x_session_id not in _sesiones:
        nueva = {
            "procesos": SimuladorProcesos(),
            "memoria": LaboratorioMemoria(),
            "memoria_virtual": MemoriaVirtual(),
            "terminal": TerminalSimulada(),
            "historial_terminal": [],
            "retos": SesionRetos(),
            "mision": MisionRecuperacion(),
            "misiones": {clase().identificador: clase() for clase in CATALOGO},
            "eventos": [],
        }
        _restaurar(nueva, x_session_id)
        _sesiones[x_session_id] = nueva
    return _sesiones[x_session_id]


def _restaurar(sesion: dict[str, Any], sesion_id: str) -> None:
    guardado = abrir().leer_progreso(sesion_id)
    if guardado is None:
        return
    completadas = set(guardado["misiones"])
    if MISION_ID in completadas:
        sesion["mision"].recompensa_entregada = True
        sesion["mision"].estado = "COMPLETED"
    for identificador, mision in sesion["misiones"].items():
        if identificador in completadas:
            mision.recompensa_entregada = True
            mision.estado = "COMPLETED"


def _guardar_progreso(sesion_id: str, sesion: dict[str, Any]) -> None:
    datos = _progreso(sesion)
    abrir().guardar_progreso(sesion_id, int(datos["xp"]), list(datos["misiones_completadas"]))


def _leccion(tema: str) -> dict[str, Any] | None:
    contenido = obtener_contenido(tema)
    if contenido is not None:
        datos = contenido.a_dict()
        datos["id"] = tema
        datos["descripcion"] = DESCRIPCIONES_TEMA.get(tema, "")
        datos["pregunta_ejemplo"] = PREGUNTAS_EJEMPLO.get(tema, "")
        for clave, valor in COMPLEMENTO.get(tema, {}).items():
            datos.setdefault(clave, valor)
        return datos
    nueva = NUEVAS.get(tema)
    if nueva is None:
        return None
    return dict(nueva)


@app.get("/api/v1/health")
def salud() -> dict[str, Any]:
    return {"ok": True, "mensaje": "EduSO AI está en marcha.", "datos": {"servicio": "eduso-api"}}


@app.get("/api/v1/modules")
def modulos() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": {"modulos": listar_modulos()}}


@app.get("/api/v1/lessons")
def lecciones() -> dict[str, Any]:
    temas = []
    for tema in ORDEN:
        leccion = _leccion(tema)
        if leccion is not None:
            temas.append(leccion)
    return {"ok": True, "mensaje": "", "datos": {"lecciones": temas}}


@app.get("/api/v1/lessons/{lesson_id}")
def leccion(lesson_id: str) -> dict[str, Any]:
    datos = _leccion(lesson_id)
    if datos is None:
        raise HTTPException(status_code=404, detail="Esa lección no existe.")
    return {"ok": True, "mensaje": "", "datos": datos}


@app.post("/api/v1/tutor/query")
def consultar_tutor(
    cuerpo: PreguntaEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    try:
        respuesta = _tutor_compartido().responder(cuerpo.pregunta)
    except PreguntaInvalidaError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="El modelo todavía no está entrenado. Ejecuta python -m src.train.",
        ) from error
    datos = respuesta.a_dict()
    datos["texto_normalizado"] = normalizar_texto(respuesta.pregunta)
    datos["acciones_visuales"] = _acciones_visuales(respuesta.intencion, respuesta.requiere_reformular)
    if x_session_id and SESION_VALIDA.fullmatch(x_session_id):
        sesion = _sesion(x_session_id)
        _anotar(sesion, "tutor", cuerpo.pregunta)
        datos["recomendacion"] = _recomendacion(sesion)
    else:
        datos["recomendacion"] = recomendar(MisionRecuperacion(), [])
    return {"ok": True, "mensaje": "", "datos": datos}


def _acciones_visuales(intencion: str | None, reformular: bool) -> list[dict[str, str]]:
    """Regla fija de tema a vista. No es una predicción del clasificador."""
    if reformular or not intencion:
        return [{"type": "REQUEST_CLARIFICATION", "targetId": "tutor", "href": "/tutor", "origen": "reglas"}]
    catalogo = {
        "procesos": [
            {"type": "OPEN_VISUALIZATION", "targetId": "process-flow", "href": "/lab/processes"},
            {"type": "OFFER_MISSION", "targetId": "system-recovery", "href": "/missions/system-recovery"},
        ],
        "memoria": [
            {"type": "SHOW_MEMORY_MAP", "targetId": "memory-map", "href": "/lab/memory"},
            {"type": "FOCUS_COMPONENT", "targetId": "ram", "href": "/lab/architecture"},
        ],
        "kernel": [
            {"type": "OPEN_LESSON", "targetId": "kernel", "href": "/learning/kernel"},
            {"type": "FOCUS_COMPONENT", "targetId": "cpu", "href": "/lab/architecture"},
        ],
        "comandos": [
            {"type": "OPEN_VISUALIZATION", "targetId": "terminal", "href": "/lab/terminal"},
            {"type": "OPEN_LESSON", "targetId": "comandos", "href": "/learning/comandos"},
        ],
        "archivos": [
            {"type": "OPEN_VISUALIZATION", "targetId": "terminal", "href": "/lab/terminal"},
            {"type": "OPEN_LESSON", "targetId": "archivos", "href": "/learning/archivos"},
        ],
    }
    return [{**accion, "origen": "reglas"} for accion in catalogo.get(intencion, [])]


def _recomendacion(sesion: dict[str, Any]) -> dict[str, str]:
    temas = list(sesion["retos"].resumen().datos.get("temas_a_reforzar") or [])
    for mision in _todas(sesion):
        if mision.estado == "IN_PROGRESS":
            return {"type": "REPEAT_MISSION", "missionId": str(mision.datos()["id"]), "origen": "reglas"}
    for mision in _todas(sesion):
        if mision.estado == "AVAILABLE":
            return {"type": "START_NEXT_MISSION", "missionId": str(mision.datos()["id"]), "origen": "reglas"}
    if temas:
        return {"type": "REINFORCE_CONCEPT", "concept": temas[0], "origen": "reglas"}
    return {"type": "PRACTICE_COMMAND", "origen": "reglas"}


def _todas(sesion: dict[str, Any]) -> list[Any]:
    return [sesion["mision"], *sesion["misiones"].values()]


def _anotar(sesion: dict[str, Any], tipo: str, detalle: str) -> None:
    sesion["eventos"].append({"tipo": tipo, "detalle": detalle.strip()[:160]})
    del sesion["eventos"][:-40]


INSIGNIAS = (
    ("system-recovery", "system-recovery-specialist", "Especialista en recuperación"),
    ("memory-crisis", "memory-guardian", "Guardián de memoria"),
    ("process-control", "process-master", "Maestro de procesos"),
    ("cpu-scheduler", "cpu-strategist", "Estratega de CPU"),
    ("terminal-operator", "terminal-operator", "Operador de terminal"),
)


def _progreso(sesion: dict[str, Any]) -> dict[str, Any]:
    resumen = sesion["retos"].resumen().datos
    completadas = [str(mision.datos()["id"]) for mision in _todas(sesion) if mision.recompensa_entregada]
    xp = 0
    if sesion["mision"].recompensa_entregada:
        xp += XP_MISION
    xp += XP_MISION_CORTA * sum(1 for mision in sesion["misiones"].values() if mision.recompensa_entregada)
    insignias = []
    if completadas:
        insignias.append({"id": "first-mission", "titulo": "Primera misión"})
    for mision_id, insignia_id, titulo in INSIGNIAS:
        if mision_id in completadas:
            insignias.append({"id": insignia_id, "titulo": titulo})
    return {
        "xp": xp,
        "nivel": nivel_de(xp),
        "misiones_completadas": completadas,
        "insignias": insignias,
        "temas_a_reforzar": resumen.get("temas_a_reforzar", []),
        "retos": resumen,
        "eventos": sesion["mision"].datos()["eventos"][-8:],
        "actividad": list(sesion["eventos"]),
        "recomendacion": _recomendacion(sesion),
        "nota_analitica": (
            "La actividad es lo registrado en la sesión. "
            "Los temas a reforzar salen de los retos fallados. "
            "El puntaje de retos es la medición de esas preguntas, no una estimación de dominio."
        ),
    }


def _tabla_csv(ruta: Path, limite: int | None = None) -> list[dict[str, str]]:
    if not ruta.is_file():
        return []
    with ruta.open(encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(archivo))
    return filas if limite is None else filas[:limite]


@app.get("/api/v1/ai/metrics")
def metricas() -> dict[str, Any]:
    if not ARCHIVO_METRICAS.is_file():
        raise HTTPException(
            status_code=404,
            detail="No hay métricas. Ejecuta python -m src.train para generarlas.",
        )
    with ARCHIVO_METRICAS.open(encoding="utf-8") as archivo:
        datos = json.load(archivo)
    datos["matriz_confusion"] = _tabla_csv(ARCHIVO_MATRIZ)
    datos["muestra_preprocesamiento"] = _tabla_csv(ARCHIVO_MUESTRA, 8)
    return {"ok": True, "mensaje": "", "datos": datos}


@app.get("/api/v1/ai/models")
def modelos() -> dict[str, Any]:
    if not ARCHIVO_METRICAS.is_file():
        raise HTTPException(status_code=404, detail="No hay métricas de modelos.")
    with ARCHIVO_METRICAS.open(encoding="utf-8") as archivo:
        datos = json.load(archivo)
    return {
        "ok": True,
        "mensaje": "",
        "datos": {
            "elegido": datos.get("modelo_elegido"),
            "comparacion": datos.get("comparacion_modelos", []),
        },
    }


@app.post("/api/v1/ai/classify")
def clasificar(cuerpo: PreguntaEntrada) -> dict[str, Any]:
    try:
        tutor = _tutor_compartido()
        inicio = time.perf_counter()
        prediccion = tutor.predictor.predecir(cuerpo.pregunta)
        latencia_ms = (time.perf_counter() - inicio) * 1000
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="El modelo todavía no está entrenado. Ejecuta python -m src.train.",
        ) from error
    return {
        "ok": True,
        "mensaje": "",
        "datos": {
            "intencion": prediccion["intencion"],
            "puntuacion": prediccion["confianza"],
            "texto_normalizado": normalizar_texto(cuerpo.pregunta),
            "latencia_ms": round(latencia_ms, 2),
            "nota": "Puntuación calibrada del clasificador sobre el dataset. No mide el dominio del estudiante.",
        },
    }


@app.get("/api/v1/concepts")
def conceptos() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": {"conceptos": list(GLOSARIO)}}


def _reporte(nombre: str, comando: str) -> dict[str, Any]:
    ruta = RAIZ / "reports" / nombre
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail=f"Ejecuta {comando}.")
    return json.loads(ruta.read_text(encoding="utf-8"))


@app.get("/api/v1/ai/neural")
def reporte_red() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": _reporte("red_neuronal.json", "python -m src.red_neuronal")}


@app.post("/api/v1/ai/neural/classify")
def clasificar_red(cuerpo: PreguntaEntrada) -> dict[str, Any]:
    ruta = RAIZ / "models" / "red_neuronal.joblib"
    if not ruta.is_file():
        raise HTTPException(status_code=404, detail="Ejecuta python -m src.red_neuronal.")
    global _red_neuronal
    if _red_neuronal is None:
        import joblib

        _red_neuronal = joblib.load(ruta)
    return {
        "ok": True,
        "mensaje": "",
        "datos": {
            "intencion": str(_red_neuronal.predict([cuerpo.pregunta])[0]),
            "nota": "La red clasifica la pregunta. No estima el dominio del estudiante.",
        },
    }


@app.get("/api/v1/ai/cnn")
def reporte_cnn() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": _reporte("cnn_hardware.json", "python -m src.cnn_hardware")}


class ImagenEntrada(BaseModel):
    imagen_base64: str = Field(default="", max_length=3_000_000)
    ejemplo: str = Field(default="", max_length=80)


@app.get("/api/v1/ai/cnn/fotos/{clase}/{nombre}")
def foto_cnn(clase: str, nombre: str) -> FileResponse:
    from src.cnn_hardware import CARPETA_FOTOS, CLASES

    if clase not in CLASES or not re.fullmatch(r"\d{2}\.(jpg|jpeg|png|webp)", nombre):
        raise HTTPException(status_code=404, detail="No está esa fotografía.")
    ruta = (CARPETA_FOTOS / clase / nombre).resolve()
    if CARPETA_FOTOS.resolve() not in ruta.parents or not ruta.is_file():
        raise HTTPException(status_code=404, detail="No está esa fotografía.")
    return FileResponse(ruta)


@app.post("/api/v1/ai/cnn/classify")
def clasificar_cnn(cuerpo: ImagenEntrada) -> dict[str, Any]:
    from src.cnn_hardware import clasificar_ejemplo, clasificar_imagen

    try:
        if cuerpo.ejemplo:
            datos = clasificar_ejemplo(cuerpo.ejemplo)
        elif cuerpo.imagen_base64:
            datos = clasificar_imagen(base64.b64decode(cuerpo.imagen_base64, validate=True))
        else:
            raise HTTPException(status_code=400, detail="Envía una fotografía.")
    except HTTPException:
        raise
    except (ValueError, OSError) as error:
        raise HTTPException(status_code=400, detail="La imagen no se pudo leer.") from error
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"ok": True, "mensaje": "", "datos": datos}


@app.get("/api/v1/ai/rnn")
def reporte_rnn() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": _reporte("rnn_intenciones.json", "python -m src.rnn_intenciones")}


@app.post("/api/v1/ai/rnn/classify")
def clasificar_rnn(cuerpo: PreguntaEntrada) -> dict[str, Any]:
    from src.rnn_intenciones import clasificar_pregunta

    try:
        datos = clasificar_pregunta(cuerpo.pregunta)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"ok": True, "mensaje": "", "datos": datos}


@app.get("/api/v1/persistence")
def persistencia() -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": describir_almacen()}


@app.post("/api/v1/auth/login")
def iniciar_sesion(cuerpo: LoginEntrada) -> dict[str, Any]:
    nombre = abrir().verificar(cuerpo.usuario, cuerpo.clave)
    if nombre is None:
        raise HTTPException(status_code=401, detail="Usuario o clave incorrectos.")
    sesion_id = "demo-estudiante"
    _sesion(sesion_id)
    return {"ok": True, "mensaje": "Sesión de demostración abierta.", "datos": {"sesionId": sesion_id, "nombre": nombre}}


@app.get("/api/v1/lab/processes")
def consultar_procesos(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    resultado = _sesion(x_session_id)["procesos"].consultar()
    datos = dict(resultado.datos)
    datos["estados"] = list(ESTADOS)
    return {"ok": resultado.ok, "mensaje": resultado.mensaje, "datos": datos}


@app.post("/api/v1/lab/processes")
def crear_proceso(
    cuerpo: ProcesoEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    resultado = _sesion(x_session_id)["procesos"].crear(
        cuerpo.nombre,
        cpu=cuerpo.cpu,
        memoria_mb=cuerpo.memoria_mb,
        prioridad=cuerpo.prioridad,
        tipo=cuerpo.tipo,
        esencial=cuerpo.esencial,
    )
    return resultado.a_dict()


@app.post("/api/v1/lab/processes/transition")
def transicionar_proceso(
    cuerpo: TransicionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    resultado = _sesion(x_session_id)["procesos"].transicionar(
        cuerpo.proceso_id, cuerpo.destino
    )
    return resultado.a_dict()


@app.post("/api/v1/lab/processes/pause")
def pausar_proceso(
    cuerpo: ProcesoMisionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _sesion(x_session_id)["procesos"].pausar(cuerpo.proceso_id).a_dict()


@app.post("/api/v1/lab/processes/resume")
def reanudar_proceso(
    cuerpo: ProcesoMisionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _sesion(x_session_id)["procesos"].reanudar(cuerpo.proceso_id).a_dict()


@app.post("/api/v1/lab/processes/priority")
def priorizar_proceso(
    cuerpo: PrioridadEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _sesion(x_session_id)["procesos"].cambiar_prioridad(cuerpo.proceso_id, cuerpo.prioridad).a_dict()


@app.post("/api/v1/lab/processes/reset")
def reiniciar_procesos(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    _sesion(x_session_id)["procesos"] = SimuladorProcesos()
    return {"ok": True, "mensaje": "El simulador de procesos volvió a empezar.", "datos": {}}


@app.get("/api/v1/lab/memory")
def consultar_memoria(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _sesion(x_session_id)["memoria"].consultar().a_dict()


@app.post("/api/v1/lab/memory/allocate")
def asignar_memoria(
    cuerpo: AsignacionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _sesion(x_session_id)["memoria"].asignar(cuerpo.proceso_id, cuerpo.megabytes).a_dict()


@app.post("/api/v1/lab/memory/release")
def liberar_memoria(
    cuerpo: LiberacionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _sesion(x_session_id)["memoria"].liberar(cuerpo.bloque_id).a_dict()


def _virtual(sesion: dict[str, Any]) -> MemoriaVirtual:
    if "memoria_virtual" not in sesion:
        sesion["memoria_virtual"] = MemoriaVirtual()
    return sesion["memoria_virtual"]


@app.get("/api/v1/lab/virtual-memory")
def consultar_memoria_virtual(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _virtual(_sesion(x_session_id)).consultar().a_dict()


@app.post("/api/v1/lab/virtual-memory/access")
def acceder_pagina(
    cuerpo: PaginaEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    return _virtual(_sesion(x_session_id)).acceder(cuerpo.pagina).a_dict()


@app.post("/api/v1/lab/virtual-memory/reset")
def reiniciar_memoria_virtual(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _virtual(_sesion(x_session_id)).reiniciar().a_dict()


@app.get("/api/v1/lab/terminal")
def consultar_terminal(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    ruta = sesion["terminal"].ruta_actual()
    return {
        "ok": True,
        "mensaje": "",
        "datos": {
            "ruta_actual": ruta,
            "historial": sesion["historial_terminal"],
        },
    }


@app.post("/api/v1/lab/terminal")
def ejecutar_terminal(
    cuerpo: ComandoEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    _conectar_terminal(sesion)
    terminal: TerminalSimulada = sesion["terminal"]
    antes = terminal.ruta_actual()
    resultado = terminal.ejecutar(cuerpo.linea)
    datos = dict(resultado.datos)
    if datos.get("limpiar_pantalla"):
        sesion["historial_terminal"] = []
    else:
        sesion["historial_terminal"].append(
            {
                "linea": cuerpo.linea,
                "ruta": antes,
                "ok": resultado.ok,
                "mensaje": resultado.mensaje,
                "salida": datos.get("salida", ""),
                "explicacion": datos.get("explicacion", ""),
            }
        )
    datos["historial"] = sesion["historial_terminal"]
    _anotar(sesion, "terminal", cuerpo.linea)
    return {"ok": resultado.ok, "mensaje": resultado.mensaje, "datos": datos}


def _conectar_terminal(sesion: dict[str, Any]) -> None:
    terminal: TerminalSimulada = sesion["terminal"]
    terminal.contexto = {
        "procesos": sesion["procesos"].consultar().datos["procesos"],
        "memoria": sesion["memoria"].consultar().datos,
    }

    def finalizar(pid: int) -> Any:
        return sesion["procesos"].transicionar(pid, "Terminado")

    terminal.al_finalizar = finalizar


@app.get("/api/v1/assessments")
def consultar_retos(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    actual = sesion["retos"].siguiente_pregunta()
    datos = dict(actual.datos)
    datos["resumen"] = sesion["retos"].resumen().datos
    return {"ok": actual.ok, "mensaje": actual.mensaje, "datos": datos}


@app.post("/api/v1/assessments/answer")
def responder_reto(
    cuerpo: RespuestaEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    resultado = sesion["retos"].responder(cuerpo.pregunta_id, cuerpo.opcion)
    _anotar(sesion, "reto", cuerpo.pregunta_id)
    return resultado.a_dict()


@app.post("/api/v1/assessments/reset")
def reiniciar_retos(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    _sesion(x_session_id)["retos"] = SesionRetos()
    return {"ok": True, "mensaje": "Los retos volvieron a empezar.", "datos": {}}


def _mision(sesion: dict[str, Any], mission_id: str) -> Any:
    if mission_id == MISION_ID:
        return sesion["mision"]
    extra = sesion["misiones"].get(mission_id)
    if extra is None:
        raise HTTPException(status_code=404, detail="Esa misión no está disponible.")
    return extra


@app.get("/api/v1/missions")
def misiones(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    return {"ok": True, "mensaje": "", "datos": {"misiones": [mision.datos() for mision in _todas(sesion)]}}


@app.get("/api/v1/missions/{mission_id}")
def mision(mission_id: str, x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _mision(_sesion(x_session_id), mission_id).consultar().a_dict()


@app.post("/api/v1/missions/{mission_id}/start")
def iniciar_mision(mission_id: str, x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _mision(_sesion(x_session_id), mission_id).iniciar().a_dict()


@app.post("/api/v1/missions/{mission_id}/terminate")
def finalizar_en_mision(
    mission_id: str,
    cuerpo: ProcesoMisionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    mision = _mision(_sesion(x_session_id), mission_id)
    if not hasattr(mision, "finalizar"):
        raise HTTPException(status_code=400, detail="Esta misión no finaliza procesos de esa forma.")
    return mision.finalizar(cuerpo.proceso_id).a_dict()


@app.post("/api/v1/missions/{mission_id}/act")
def actuar_en_mision(
    mission_id: str,
    cuerpo: AccionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    mision = _mision(_sesion(x_session_id), mission_id)
    if not hasattr(mision, "actuar"):
        raise HTTPException(status_code=400, detail="Esta misión se resuelve con sus acciones propias.")
    return mision.actuar(cuerpo.accion, cuerpo.payload).a_dict()


@app.post("/api/v1/missions/{mission_id}/hint")
def pista_mision(mission_id: str, x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return _mision(_sesion(x_session_id), mission_id).pista().a_dict()


@app.post("/api/v1/missions/{mission_id}/evaluate")
def evaluar_mision(
    mission_id: str,
    cuerpo: JustificacionEntrada,
    x_session_id: str | None = Header(default=None),
) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    resultado = _mision(sesion, mission_id).evaluar(cuerpo.justificacion)
    _guardar_progreso(x_session_id, sesion)
    return resultado.a_dict()


@app.get("/api/v1/learning/progress")
def progreso(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    sesion = _sesion(x_session_id)
    datos = _progreso(sesion)
    abrir().guardar_progreso(x_session_id, int(datos["xp"]), list(datos["misiones_completadas"]))
    return {"ok": True, "mensaje": "", "datos": datos}


@app.get("/api/v1/learning/recommendations")
def recomendaciones(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": _recomendacion(_sesion(x_session_id))}


@app.get("/api/v1/achievements")
def logros(x_session_id: str | None = Header(default=None)) -> dict[str, Any]:
    return {"ok": True, "mensaje": "", "datos": {"insignias": _progreso(_sesion(x_session_id))["insignias"]}}


@app.post("/api/v1/lab/cpu")
def planificar_cpu(cuerpo: PlanEntrada) -> dict[str, Any]:
    trabajos = [trabajo.model_dump() for trabajo in cuerpo.trabajos]
    return planificar(cuerpo.algoritmo, trabajos, cuerpo.quantum).a_dict()
