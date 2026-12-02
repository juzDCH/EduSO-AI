"""Persistencia de la sesión de demostración.

SQLite es el almacén local. Si las variables EDUSO_MYSQL_* están completas y
el servidor responde, se usa MySQL. No hay PostgreSQL.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USUARIO_DEMO = "estudiante"
CLAVE_DEMO = "eduso-demo"


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash(clave: str, sal: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", clave.encode("utf-8"), sal, 120_000).hex()


class AlmacenSQLite:
    def __init__(self, ruta: str) -> None:
        self.ruta = ruta
        self.motor = "sqlite"
        if ruta != ":memory:":
            Path(ruta).parent.mkdir(parents=True, exist_ok=True)
        self._conexion = sqlite3.connect(ruta, check_same_thread=False)
        self._conexion.row_factory = sqlite3.Row
        self._preparar()

    def _preparar(self) -> None:
        self._conexion.executescript(
            """
            CREATE TABLE IF NOT EXISTS sesiones (
                id TEXT PRIMARY KEY,
                xp INTEGER NOT NULL,
                misiones TEXT NOT NULL,
                actualizado TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS usuarios (
                usuario TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                hash_clave TEXT NOT NULL,
                sal TEXT NOT NULL
            );
            """
        )
        self._asegurar_demo()

    def _asegurar_demo(self) -> None:
        existe = self._conexion.execute("SELECT usuario FROM usuarios WHERE usuario = ?", (USUARIO_DEMO,)).fetchone()
        if existe is not None:
            return
        sal = os.urandom(16)
        clave = os.environ.get("EDUSO_DEMO_PASSWORD", CLAVE_DEMO)
        self._conexion.execute(
            "INSERT INTO usuarios (usuario, nombre, hash_clave, sal) VALUES (?, ?, ?, ?)",
            (USUARIO_DEMO, "Estudiante de demostración", _hash(clave, sal), sal.hex()),
        )
        self._conexion.commit()

    def guardar_progreso(self, sesion_id: str, xp: int, misiones: list[str]) -> None:
        self._conexion.execute(
            """
            INSERT INTO sesiones (id, xp, misiones, actualizado) VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET xp = excluded.xp, misiones = excluded.misiones, actualizado = excluded.actualizado
            """,
            (sesion_id, xp, ",".join(misiones), _ahora()),
        )
        self._conexion.commit()

    def leer_progreso(self, sesion_id: str) -> dict | None:
        fila = self._conexion.execute("SELECT xp, misiones FROM sesiones WHERE id = ?", (sesion_id,)).fetchone()
        if fila is None:
            return None
        misiones = [item for item in str(fila["misiones"]).split(",") if item]
        return {"xp": int(fila["xp"]), "misiones": misiones}

    def verificar(self, usuario: str, clave: str) -> str | None:
        fila = self._conexion.execute(
            "SELECT nombre, hash_clave, sal FROM usuarios WHERE usuario = ?",
            (usuario.strip(),),
        ).fetchone()
        if fila is None:
            return None
        calculado = _hash(clave, bytes.fromhex(fila["sal"]))
        if not hmac.compare_digest(calculado, fila["hash_clave"]):
            return None
        return str(fila["nombre"])

    def describir(self) -> dict:
        return {"motor": self.motor, "destino": self.ruta, "aviso": ""}


class AlmacenMySQL(AlmacenSQLite):
    """Misma interfaz. La conexión y el SQL de creación cambian."""

    def __init__(self, conexion, destino: str) -> None:
        self.ruta = destino
        self.motor = "mysql"
        self._conexion = conexion
        self._preparar()

    def _preparar(self) -> None:
        cursor = self._conexion.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sesiones (
                id VARCHAR(64) PRIMARY KEY,
                xp INT NOT NULL,
                misiones VARCHAR(400) NOT NULL,
                actualizado VARCHAR(40) NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                usuario VARCHAR(40) PRIMARY KEY,
                nombre VARCHAR(80) NOT NULL,
                hash_clave VARCHAR(128) NOT NULL,
                sal VARCHAR(64) NOT NULL
            )
            """
        )
        self._conexion.commit()
        self._asegurar_demo()

    def _asegurar_demo(self) -> None:
        cursor = self._conexion.cursor()
        cursor.execute("SELECT usuario FROM usuarios WHERE usuario = %s", (USUARIO_DEMO,))
        if cursor.fetchone() is not None:
            return
        sal = os.urandom(16)
        clave = os.environ.get("EDUSO_DEMO_PASSWORD", CLAVE_DEMO)
        cursor.execute(
            "INSERT INTO usuarios (usuario, nombre, hash_clave, sal) VALUES (%s, %s, %s, %s)",
            (USUARIO_DEMO, "Estudiante de demostración", _hash(clave, sal), sal.hex()),
        )
        self._conexion.commit()

    def _ejecutar(self, sql: str, parametros: tuple) -> None:
        cursor = self._conexion.cursor()
        cursor.execute(sql, parametros)
        self._conexion.commit()

    def guardar_progreso(self, sesion_id: str, xp: int, misiones: list[str]) -> None:
        self._ejecutar(
            """
            INSERT INTO sesiones (id, xp, misiones, actualizado) VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE xp = VALUES(xp), misiones = VALUES(misiones), actualizado = VALUES(actualizado)
            """,
            (sesion_id, xp, ",".join(misiones), _ahora()),
        )

    def leer_progreso(self, sesion_id: str) -> dict | None:
        cursor = self._conexion.cursor()
        cursor.execute("SELECT xp, misiones FROM sesiones WHERE id = %s", (sesion_id,))
        fila = cursor.fetchone()
        if fila is None:
            return None
        xp, misiones = fila
        return {"xp": int(xp), "misiones": [item for item in str(misiones).split(",") if item]}

    def verificar(self, usuario: str, clave: str) -> str | None:
        cursor = self._conexion.cursor()
        cursor.execute(
            "SELECT nombre, hash_clave, sal FROM usuarios WHERE usuario = %s",
            (usuario.strip(),),
        )
        fila = cursor.fetchone()
        if fila is None:
            return None
        nombre, hash_clave, sal = fila
        calculado = _hash(clave, bytes.fromhex(sal))
        if not hmac.compare_digest(calculado, hash_clave):
            return None
        return str(nombre)


_almacen: AlmacenSQLite | None = None
_aviso = ""


def abrir() -> AlmacenSQLite:
    global _almacen, _aviso
    if _almacen is not None:
        return _almacen
    host = os.environ.get("EDUSO_MYSQL_HOST", "").strip()
    if host:
        try:
            import pymysql

            conexion = pymysql.connect(
                host=host,
                port=int(os.environ.get("EDUSO_MYSQL_PORT", "3306")),
                user=os.environ.get("EDUSO_MYSQL_USER", "eduso"),
                password=os.environ.get("EDUSO_MYSQL_PASSWORD", ""),
                database=os.environ.get("EDUSO_MYSQL_DATABASE", "eduso"),
                connect_timeout=3,
                autocommit=False,
            )
            _almacen = AlmacenMySQL(conexion, f"mysql://{host}/{os.environ.get('EDUSO_MYSQL_DATABASE', 'eduso')}")
            return _almacen
        except Exception as error:
            _aviso = f"MySQL no está disponible ({error.__class__.__name__}). Se usa SQLite."
    ruta = os.environ.get("EDUSO_SQLITE", str(ROOT / "data" / "eduso.sqlite"))
    _almacen = AlmacenSQLite(ruta)
    return _almacen


def describir() -> dict:
    datos = abrir().describir()
    if _aviso:
        datos["aviso"] = _aviso
    return datos
