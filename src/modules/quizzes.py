"""Retos de opción múltiple sobre las intenciones del tutor."""

from __future__ import annotations

from dataclasses import dataclass

from src.modules.contracts import ResultadoOperacion


@dataclass(frozen=True)
class PreguntaReto:
    id: str
    tema: str
    enunciado: str
    opciones: tuple[str, ...]
    correcta: int
    explicacion: str


BANCO_PREGUNTAS = (
    PreguntaReto(
        "procesos-1", "procesos", "¿Qué crea el sistema operativo al ejecutar un programa?",
        ("Un directorio", "Un proceso", "Un controlador"), 1,
        "Un proceso es una instancia de un programa en ejecución con recursos asignados.",
    ),
    PreguntaReto(
        "memoria-1", "memoria", "¿Qué ocurre al apagar el equipo con los datos guardados solo en RAM?",
        ("Se guardan en el disco", "Se comprimen", "Se pierden"), 2,
        "La RAM es volátil. Para conservar datos, hay que guardarlos en un medio persistente.",
    ),
    PreguntaReto(
        "kernel-1", "kernel", "¿Cómo solicita un programa un servicio al kernel?",
        ("Con una llamada al sistema", "Cambiando de directorio", "Renombrando el ejecutable"), 0,
        "Una llamada al sistema permite solicitar servicios como leer un archivo o crear un proceso.",
    ),
    PreguntaReto(
        "comandos-1", "comandos", "¿Qué comando muestra la ruta del directorio actual?",
        ("ls", "cd", "pwd"), 2,
        "pwd muestra la ruta actual. ls lista elementos y cd cambia de directorio.",
    ),
    PreguntaReto(
        "archivos-1", "archivos", "¿Qué elemento sirve para agrupar archivos y subdirectorios?",
        ("Un directorio", "Un archivo de texto", "Una extensión"), 0,
        "Un directorio organiza entradas que pueden corresponder a archivos u otros directorios.",
    ),
    PreguntaReto(
        "procesos-2", "procesos", "¿En qué estado está un proceso que puede usar la CPU y espera su turno?",
        ("Bloqueado", "Listo", "Terminado"), 1,
        "Un proceso listo puede ejecutarse cuando el planificador le asigne tiempo de CPU.",
    ),
    PreguntaReto(
        "memoria-2", "memoria", "¿Para qué usa RAM un editor de texto mientras está abierto?",
        ("Para conservar cambios con el equipo apagado", "Para organizar carpetas del disco",
         "Para mantener a mano instrucciones y datos que está usando"), 2,
        "La RAM da acceso rápido a los datos e instrucciones que necesita el proceso activo.",
    ),
    PreguntaReto(
        "kernel-2", "kernel", "¿Cuál es una tarea del kernel?",
        ("Coordinar el acceso de los procesos a la CPU", "Redactar documentos",
         "Dibujar las diapositivas de una presentación"), 0,
        "El kernel coordina recursos compartidos como CPU, memoria y dispositivos.",
    ),
    PreguntaReto(
        "comandos-2", "comandos", "¿Qué hace cd .. en la terminal?",
        ("Lista los archivos", "Va al directorio padre", "Limpia la pantalla"), 1,
        "En una ruta, .. representa el directorio padre. En la raíz, la ubicación sigue siendo /.",
    ),
    PreguntaReto(
        "archivos-2", "archivos", "¿Qué comando crea un archivo vacío llamado notas.txt si aún no existe?",
        ("pwd", "mkdir notas.txt", "touch notas.txt"), 2,
        "touch crea el archivo vacío si hace falta. mkdir crea un directorio.",
    ),
)


class SesionRetos:
    """Recorre el banco en orden y registra un intento por pregunta."""

    def __init__(self) -> None:
        self._respuestas: list[bool] = []

    def siguiente_pregunta(self) -> ResultadoOperacion:
        """Muestra la pregunta pendiente sin adelantar ni revelar su respuesta."""
        indice = len(self._respuestas)
        if indice == len(BANCO_PREGUNTAS):
            return ResultadoOperacion.exito("Completaste todos los retos.", self.resumen().datos)
        pregunta = BANCO_PREGUNTAS[indice]
        return ResultadoOperacion.exito(pregunta.enunciado, {
            "finalizado": False,
            "numero": indice + 1,
            "total": len(BANCO_PREGUNTAS),
            "pregunta": {
                "id": pregunta.id,
                "tema": pregunta.tema,
                "enunciado": pregunta.enunciado,
                "opciones": list(pregunta.opciones),
            },
        })

    def responder(self, pregunta_id: str, opcion: int) -> ResultadoOperacion:
        """Evalúa el índice de opción, empezando en cero."""
        indice = len(self._respuestas)
        if indice == len(BANCO_PREGUNTAS):
            return ResultadoOperacion.error("La sesión ya terminó.", self.resumen().datos)
        pregunta = BANCO_PREGUNTAS[indice]
        if pregunta_id != pregunta.id:
            return ResultadoOperacion.error("Elige una opción de la pregunta actual.")
        if type(opcion) is not int or not 0 <= opcion < len(pregunta.opciones):
            return ResultadoOperacion.error("Selecciona una de las opciones disponibles.")
        acierto = opcion == pregunta.correcta
        self._respuestas.append(acierto)
        datos = self.resumen().datos
        datos.update({
            "pregunta_id": pregunta.id,
            "tema": pregunta.tema,
            "acierto": acierto,
            "opcion_correcta": pregunta.correcta,
            "explicacion": pregunta.explicacion,
        })
        mensaje = "¡Correcto!" if acierto else "Respuesta incorrecta."
        return ResultadoOperacion.exito(mensaje, datos)

    def resumen(self) -> ResultadoOperacion:
        """Devuelve el puntaje acumulado y los temas con alguna respuesta incorrecta."""
        respondidas = len(self._respuestas)
        aciertos = sum(self._respuestas)
        temas = {
            pregunta.tema for pregunta, acierto in zip(BANCO_PREGUNTAS, self._respuestas)
            if not acierto
        }
        return ResultadoOperacion.exito("Resumen de la sesión.", {
            "respondidas": respondidas,
            "total": len(BANCO_PREGUNTAS),
            "puntaje": aciertos,
            "finalizado": respondidas == len(BANCO_PREGUNTAS),
            "temas_a_reforzar": sorted(temas),
        })

