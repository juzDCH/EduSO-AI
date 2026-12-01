"""Terminal educativa con un árbol de archivos por sesión."""

from __future__ import annotations

import shlex

from src.modules.contracts import ResultadoOperacion


Directorio = dict[str, "Directorio | None"]
_INICIO = ("home", "estudiante")
_COMANDOS = {
    "pwd": ("pwd", "Muestra la ruta absoluta del directorio actual."),
    "ls": ("ls [directorio]", "Lista el contenido de un directorio."),
    "cd": ("cd [directorio]", "Cambia de directorio. Sin argumento, vuelve al inicio."),
    "mkdir": ("mkdir <ruta>", "Crea un directorio dentro de un directorio existente."),
    "touch": ("touch <ruta>", "Crea un archivo vacío o conserva el archivo si ya existe."),
    "clear": ("clear", "Solicita limpiar la pantalla de la terminal."),
}


class TerminalSimulada:
    """Conserva el directorio actual y los cambios hechos en una sesión."""

    def __init__(self) -> None:
        self._raiz: Directorio = {
            "home": {"estudiante": {"documentos": {}, "bienvenida.txt": None}},
        }
        self._actual = _INICIO

    def ejecutar(self, linea: str) -> ResultadoOperacion:
        """Interpreta una línea y devuelve salida, explicación y ruta actual."""
        explicacion = ""
        try:
            if not isinstance(linea, str) or not linea.strip():
                raise ValueError("Escribe uno de estos comandos: " + ", ".join(_COMANDOS) + ".")
            if any(caracter in linea for caracter in "\x00\r\n|&;<>"):
                raise ValueError("Escribe un solo comando, sin operadores ni saltos de línea.")
            try:
                comando, *argumentos = shlex.split(linea)
            except ValueError as error:
                raise ValueError("Revisa que las comillas y los escapes estén completos.") from error
            if comando not in _COMANDOS:
                disponibles = ", ".join(_COMANDOS)
                raise ValueError(f"Comando desconocido: {comando}. Prueba con {disponibles}.")
            uso, explicacion = _COMANDOS[comando]
            minimo = int(comando in {"mkdir", "touch"})
            maximo = int(comando not in {"pwd", "clear"})
            if not minimo <= len(argumentos) <= maximo:
                raise ValueError(f"Uso: {uso}.")
            if argumentos and (not argumentos[0] or argumentos[0].startswith("-")):
                raise ValueError(f"Indica una ruta válida sin opciones. Uso: {uso}.")
            salida = self._aplicar(comando, argumentos[0] if argumentos else "")
        except ValueError as error:
            return ResultadoOperacion.error(str(error), self._datos("", explicacion))
        return ResultadoOperacion.exito(
            explicacion, self._datos(salida, explicacion, limpiar=comando == "clear")
        )

    def _datos(self, salida: str, explicacion: str, limpiar: bool = False) -> dict[str, str | bool]:
        return {
            "salida": salida,
            "explicacion": explicacion,
            "ruta_actual": "/" + "/".join(self._actual),
            "limpiar_pantalla": limpiar,
        }

    def _directorio(self, ruta: str) -> tuple[tuple[str, ...], Directorio]:
        partes: list[str] = []
        nodos = [self._raiz]
        prefijo = () if ruta.startswith("/") else self._actual
        for parte in (*prefijo, *ruta.split("/")):
            if parte in {"", "."}:
                continue
            if parte == "..":
                if partes:
                    partes.pop()
                    nodos.pop()
                continue
            directorio = nodos[-1]
            if parte not in directorio:
                raise ValueError(f"No existe el directorio «{parte}» en la ruta «{ruta}».")
            hijo = directorio[parte]
            if hijo is None:
                raise ValueError(f"«{parte}» es un archivo. Indica un directorio.")
            partes.append(parte)
            nodos.append(hijo)
        return tuple(partes), nodos[-1]

    def _aplicar(self, comando: str, ruta: str) -> str:
        if comando == "pwd":
            return "/" + "/".join(self._actual)
        if comando == "clear":
            return ""
        if comando == "ls":
            _, directorio = self._directorio(ruta or ".")
            return "\n".join(
                nombre + ("/" if directorio[nombre] is not None else "")
                for nombre in sorted(directorio)
            )
        if comando == "cd":
            self._actual, _ = self._directorio(ruta or "/" + "/".join(_INICIO))
            return ""
        return self._crear(comando, ruta)

    def _crear(self, comando: str, ruta: str) -> str:
        if comando == "touch" and ruta.endswith("/"):
            raise ValueError("Para crear un archivo, escribe su nombre sin una barra final.")
        padre, separador, nombre = ruta.rstrip("/").rpartition("/")
        if nombre in {"", ".", ".."}:
            raise ValueError("La ruta debe terminar con un nombre de archivo o directorio.")
        ruta_padre = padre or ("/" if separador else ".")
        _, directorio = self._directorio(ruta_padre)
        if nombre in directorio:
            if comando == "touch" and directorio[nombre] is None:
                return f"El archivo «{nombre}» ya existe."
            raise ValueError(f"Ya existe un elemento llamado «{nombre}» en ese directorio.")
        directorio[nombre] = {} if comando == "mkdir" else None
        tipo = "Directorio" if comando == "mkdir" else "Archivo"
        return f"{tipo} creado: {nombre}"
