"""Terminal educativa con un árbol de archivos por sesión."""

from __future__ import annotations

import shlex

from src.modules.contracts import ResultadoOperacion


Directorio = dict[str, "Directorio | None"]
_INICIO = ("home", "estudiante")
_COMANDOS = {
    "help": ("help", "Lista los comandos de esta terminal virtual."),
    "pwd": ("pwd", "Muestra la ruta absoluta del directorio actual."),
    "ls": ("ls [directorio]", "Lista el contenido de un directorio."),
    "cd": ("cd [directorio]", "Cambia de directorio. Sin argumento, vuelve al inicio."),
    "mkdir": ("mkdir <ruta>", "Crea un directorio dentro de un directorio existente."),
    "touch": ("touch <ruta>", "Crea un archivo vacío o conserva el archivo si ya existe."),
    "cat": ("cat <archivo>", "Muestra el contenido de un archivo virtual."),
    "echo": ("echo <texto>", "Escribe el texto en la pantalla. No crea archivos ni usa el sistema real."),
    "cp": ("cp <origen> <destino>", "Copia un archivo dentro del árbol virtual."),
    "mv": ("mv <origen> <destino>", "Mueve o renombra un archivo dentro del árbol virtual."),
    "rm": ("rm <archivo>", "Borra un archivo. No borra directorios ni nada fuera de la simulación."),
    "whoami": ("whoami", "Muestra el usuario de la sesión educativa."),
    "ps": ("ps", "Lista los procesos del laboratorio conectado, no los de Windows."),
    "top": ("top", "Muestra una instantánea de esos procesos."),
    "free": ("free", "Muestra la RAM del laboratorio didáctico de 100 MB."),
    "df": ("df", "Resume el árbol de archivos virtual."),
    "kill": ("kill <pid>", "Pide finalizar un proceso del laboratorio si la transición es válida."),
    "history": ("history", "Muestra los comandos anteriores de esta sesión."),
    "clear": ("clear", "Solicita limpiar la pantalla de la terminal."),
}
_SIN_ARGUMENTOS = {"help", "pwd", "clear", "whoami", "ps", "top", "free", "df", "history"}
_UN_ARGUMENTO = {"ls", "cd", "mkdir", "touch", "cat", "rm", "kill"}


class TerminalSimulada:
    """Conserva el directorio actual y los cambios hechos en una sesión."""

    def __init__(self) -> None:
        self._raiz: Directorio = {
            "home": {"estudiante": {"documentos": {}, "bienvenida.txt": None}},
        }
        self._actual = _INICIO
        self._historial: list[str] = []
        self.contexto: dict = {}
        self.al_finalizar = None

    def ruta_actual(self) -> str:
        return "/" + "/".join(self._actual)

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
            if any(not argumento or argumento.startswith("-") for argumento in argumentos):
                raise ValueError(f"Indica una ruta válida sin opciones. Uso: {uso}.")
            if comando in _SIN_ARGUMENTOS and argumentos:
                raise ValueError(f"Uso: {uso}.")
            if comando in _UN_ARGUMENTO and len(argumentos) != 1 and not (comando in {"ls", "cd"} and len(argumentos) == 0):
                raise ValueError(f"Uso: {uso}.")
            if comando == "echo" and not argumentos:
                raise ValueError(f"Uso: {uso}.")
            if comando in {"cp", "mv"} and len(argumentos) != 2:
                raise ValueError(f"Uso: {uso}.")
            salida = self._aplicar(comando, argumentos)
            if comando != "history":
                self._historial.append(linea.strip())
        except ValueError as error:
            if linea.strip() and not linea.strip().startswith("history"):
                self._historial.append(linea.strip())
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

    def _aplicar(self, comando: str, argumentos: list[str]) -> str:
        if comando == "help":
            return "\n".join(f"{uso} — {texto}" for uso, texto in _COMANDOS.values())
        if comando == "whoami":
            return "estudiante"
        if comando == "history":
            return "\n".join(self._historial)
        if comando == "ps" or comando == "top":
            return self._procesos(comando)
        if comando == "free":
            return self._memoria()
        if comando == "df":
            return "Sistema de archivos virtual. No es el disco de tu computadora."
        if comando == "echo":
            return " ".join(argumentos)
        if comando == "kill":
            return self._kill(argumentos[0])
        if comando in {"cp", "mv"}:
            return self._copiar_o_mover(comando, argumentos[0], argumentos[1])
        ruta = argumentos[0] if argumentos else ""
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
        if comando == "cat":
            return self._leer(ruta)
        if comando == "rm":
            return self._borrar(ruta)
        return self._crear(comando, ruta)

    def _procesos(self, comando: str) -> str:
        procesos = self.contexto.get("procesos") or []
        if not procesos:
            return "No hay procesos del laboratorio conectados. Este comando no mira Windows."
        filas = [f"{proceso['id']} {proceso['nombre']} {proceso['estado']}" for proceso in procesos]
        if comando == "top":
            return "Instantánea del laboratorio, no un monitor del equipo real.\n" + "\n".join(filas)
        return "\n".join(filas)

    def _memoria(self) -> str:
        memoria = self.contexto.get("memoria") or {}
        if "total_mb" not in memoria:
            return "free no mide la RAM real. El laboratorio didáctico usa 100 MB cuando está conectado."
        return (
            f"total {memoria['total_mb']} MB, usado {memoria['usado_mb']} MB, "
            f"libre {memoria['libre_mb']} MB. Cifras del laboratorio, no del equipo."
        )

    def _kill(self, texto: str) -> str:
        if not texto.isdigit():
            raise ValueError("Uso: kill <pid>. El identificador pertenece al laboratorio.")
        if self.al_finalizar is None:
            raise ValueError("kill no se ejecuta en el sistema anfitrión. Úsalo desde el laboratorio.")
        resultado = self.al_finalizar(int(texto))
        if not resultado.ok:
            raise ValueError(resultado.mensaje)
        return resultado.mensaje

    def _leer(self, ruta: str) -> str:
        directorio, nombre = self._padre(ruta)
        if nombre not in directorio:
            raise ValueError(f"No existe el archivo «{nombre}».")
        if directorio[nombre] is not None:
            raise ValueError("cat lee archivos, no directorios.")
        return ""

    def _borrar(self, ruta: str) -> str:
        directorio, nombre = self._padre(ruta)
        if nombre not in directorio:
            raise ValueError(f"No existe «{nombre}».")
        if directorio[nombre] is not None:
            raise ValueError("rm no borra directorios en este laboratorio.")
        del directorio[nombre]
        return f"Archivo eliminado: {nombre}"

    def _copiar_o_mover(self, comando: str, origen: str, destino: str) -> str:
        origen_dir, origen_nombre = self._padre(origen)
        if origen_nombre not in origen_dir or origen_dir[origen_nombre] is not None:
            raise ValueError("Solo se copian o mueven archivos, no directorios.")
        destino_dir, destino_nombre = self._padre(destino)
        if destino_nombre in destino_dir:
            raise ValueError(f"Ya existe «{destino_nombre}».")
        destino_dir[destino_nombre] = None
        if comando == "mv":
            del origen_dir[origen_nombre]
        return f"Archivo {'movido' if comando == 'mv' else 'copiado'}: {destino_nombre}"

    def _padre(self, ruta: str) -> tuple[Directorio, str]:
        padre, separador, nombre = ruta.rstrip("/").rpartition("/")
        if nombre in {"", ".", ".."}:
            raise ValueError("La ruta debe terminar con un nombre.")
        _, directorio = self._directorio(padre or ("/" if separador else "."))
        return directorio, nombre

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
