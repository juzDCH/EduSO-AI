"""Descarga fotografías de hardware desde Wikimedia Commons.

Solo guarda archivos con licencia libre indicada por Commons. El manifiesto
queda en data/hardware/manifiesto.csv.
"""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINO = ROOT / "data" / "hardware"
CONSULTAS = {
    "cpu": ("Intel CPU processor", "AMD microprocessor", "processor pins CPU"),
    "ram": ("DDR memory module", "RAM stick computer", "DIMM memory"),
    "almacenamiento": ("hard disk drive", "solid state drive", "computer hard drive"),
    "placa": ("computer motherboard", "PC motherboard"),
}
OMITIR_TITULO = ("acorn", "2nd processor", "second processor")
LICENCIAS = ("public domain", "cc0", "cc by", "cc-by")
POR_CLASE = 12
AGENTE = "EduSO-AI/1.0 (educational operating-system lab; local demo)"


def _texto_licencia(metadatos: dict) -> str:
    partes = []
    for clave in ("LicenseShortName", "License", "UsageTerms"):
        valor = metadatos.get(clave) or {}
        if isinstance(valor, dict):
            partes.append(str(valor.get("value", "")))
    return " ".join(partes).lower()


def _libre(licencia: str) -> bool:
    if any(marca in licencia for marca in (" nc", "-nc", " nd", "-nd", "copyrighted fair use", "all rights reserved")):
        return False
    return any(marca in licencia for marca in LICENCIAS)


def _buscar(consulta: str) -> list[dict]:
    parametros = urllib.parse.urlencode(
        {
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrlimit": "40",
            "gsrsearch": consulta,
            "prop": "imageinfo",
            "iiprop": "url|mime|extmetadata",
            "iiurlwidth": "160",
        }
    )
    pedido = urllib.request.Request(
        "https://commons.wikimedia.org/w/api.php?" + parametros,
        headers={"User-Agent": AGENTE},
    )
    with urllib.request.urlopen(pedido, timeout=30) as respuesta:
        datos = json.load(respuesta)
    paginas = datos.get("query", {}).get("pages", {})
    return list(paginas.values())


def _descargar(url: str, destino: Path) -> None:
    pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(pedido, timeout=30) as respuesta:
        destino.write_bytes(respuesta.read())


def descargar(solo: set[str] | None = None) -> int:
    DESTINO.mkdir(parents=True, exist_ok=True)
    filas = []
    for clase, consultas in CONSULTAS.items():
        if solo and clase not in solo:
            continue
        carpeta = DESTINO / clase
        carpeta.mkdir(exist_ok=True)
        guardadas = 0
        vistos: set[str] = set()
        for consulta in consultas:
            if guardadas >= POR_CLASE:
                break
            for pagina in _buscar(consulta):
                if guardadas >= POR_CLASE:
                    break
                titulo = str(pagina.get("title", ""))
                if titulo in vistos or any(marca in titulo.lower() for marca in OMITIR_TITULO):
                    continue
                vistos.add(titulo)
                info = (pagina.get("imageinfo") or [None])[0]
                if not info:
                    continue
                mime = str(info.get("mime", ""))
                if mime not in {"image/jpeg", "image/png", "image/webp"}:
                    continue
                licencia = _texto_licencia(info.get("extmetadata") or {})
                if not _libre(licencia):
                    continue
                url = info.get("thumburl") or info.get("url")
                if not url:
                    continue
                extension = ".png" if mime == "image/png" else ".webp" if mime == "image/webp" else ".jpg"
                nombre = f"{guardadas + 1:02d}{extension}"
                _descargar(url, carpeta / nombre)
                filas.append(
                    {
                        "clase": clase,
                        "archivo": f"{clase}/{nombre}",
                        "titulo": titulo.removeprefix("File:"),
                        "licencia": licencia,
                        "url": info.get("descriptionurl") or url,
                    }
                )
                guardadas += 1
        if guardadas < 4:
            raise RuntimeError(f"Commons devolvió solo {guardadas} fotos libres para {clase}.")
    manifiesto = DESTINO / "manifiesto.csv"
    previas = []
    if solo and manifiesto.is_file():
        with manifiesto.open(encoding="utf-8", newline="") as archivo:
            previas = [fila for fila in csv.DictReader(archivo) if fila["clase"] not in solo]
    with manifiesto.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["clase", "archivo", "titulo", "licencia", "url"])
        escritor.writeheader()
        escritor.writerows(previas + filas)
    return len(filas)


if __name__ == "__main__":
    import sys

    pedidas = {nombre for nombre in sys.argv[1:] if nombre in CONSULTAS}
    print(descargar(pedidas or None))
