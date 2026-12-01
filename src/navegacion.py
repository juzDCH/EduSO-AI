"""Decisiones de navegación que no dependen de Streamlit.

El estado sale de ``listar_modulos()``. Una pantalla se habilita solo cuando
el catálogo dice ``listo=True``.
"""

from __future__ import annotations

from src.modules.catalog import listar_modulos


VISTAS = (
    "Inicio",
    "Explorar temas",
    "Tutor IA",
    "Procesos",
    "Memoria",
    "Terminal",
    "Retos",
)

VISTA_POR_MODULO = {
    "tutor": "Tutor IA",
    "procesos": "Procesos",
    "memoria": "Memoria",
    "terminal": "Terminal",
    "retos": "Retos",
}


def modulos() -> list[dict[str, str | bool]]:
    return listar_modulos()


def buscar_modulo(clave: str) -> dict[str, str | bool] | None:
    for modulo in modulos():
        if modulo["clave"] == clave:
            return modulo
    return None


def esta_listo(clave: str) -> bool:
    modulo = buscar_modulo(clave)
    return bool(modulo and modulo["listo"])


def etiqueta_estado(listo: bool) -> str:
    return "Listo" if listo else "En desarrollo"


def vista_de_modulo(clave: str) -> str | None:
    if buscar_modulo(clave) is None:
        return None
    return VISTA_POR_MODULO.get(clave)
