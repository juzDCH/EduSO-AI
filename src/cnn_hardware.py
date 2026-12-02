"""CNN pequeña para fotografías de hardware.

El modelo que se guarda ve fotos de CPU, RAM, almacenamiento y placa base
descargadas de Wikimedia Commons. `figura` solo sirve para comprobar que la
red aprende un patrón dibujado; esa prueba no es la métrica publicada.
"""

from __future__ import annotations

import io
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUTA_PESOS = ROOT / "models" / "cnn_hardware.npz"
RUTA_REPORTE = ROOT / "reports" / "cnn_hardware.json"
CLASES = ("cpu", "ram", "almacenamiento", "placa")
TAMANO = 16
TAMANO_FOTO = 32
CARPETA_FOTOS = ROOT / "data" / "hardware"


def figura(clase: str, rng: np.random.Generator, ruido: float = 0.05) -> np.ndarray:
    if clase not in CLASES:
        raise ValueError("La figura debe ser cpu, ram, almacenamiento o placa.")
    imagen = np.zeros((TAMANO, TAMANO), dtype=np.float64)
    if clase == "cpu":
        imagen[2:14:3, 2:14] = 1.0
    elif clase == "ram":
        imagen[2:14, 2:14:3] = 1.0
    elif clase == "almacenamiento":
        np.fill_diagonal(imagen, 1.0)
        imagen = np.maximum(imagen, np.fliplr(np.eye(TAMANO)))
    else:
        imagen[0, :] = imagen[-1, :] = imagen[:, 0] = imagen[:, -1] = 1.0
    return np.clip(imagen + rng.normal(0.0, ruido, imagen.shape), 0.0, 1.0)


def _lote(cantidad: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    imagenes = []
    etiquetas = []
    for indice in range(cantidad):
        clase = indice % len(CLASES)
        imagenes.append(figura(CLASES[clase], rng))
        etiquetas.append(clase)
    return np.stack(imagenes), np.array(etiquetas, dtype=np.int64)


def _conv(imagenes: np.ndarray, pesos: np.ndarray) -> np.ndarray:
    filtros, alto, ancho = pesos.shape
    n, _, _ = imagenes.shape
    salida_alto = imagenes.shape[1] - alto + 1
    salida_ancho = imagenes.shape[2] - ancho + 1
    columnas = []
    for fila in range(alto):
        for columna in range(ancho):
            columnas.append(imagenes[:, fila : fila + salida_alto, columna : columna + salida_ancho].reshape(n, -1))
    col = np.stack(columnas, axis=1)
    return np.einsum("fo,nox->nfx", pesos.reshape(filtros, -1), col).reshape(n, filtros, salida_alto, salida_ancho)


def _conv_atras(imagenes: np.ndarray, gradiente: np.ndarray, pesos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    filtros, alto, ancho = pesos.shape
    n = imagenes.shape[0]
    grad_pesos = np.zeros_like(pesos)
    grad_entrada = np.zeros_like(imagenes)
    for filtro in range(filtros):
        for fila in range(alto):
            for columna in range(ancho):
                ventana = imagenes[:, fila : fila + gradiente.shape[2], columna : columna + gradiente.shape[3]]
                grad_pesos[filtro, fila, columna] = np.sum(gradiente[:, filtro] * ventana)
                grad_entrada[:, fila : fila + gradiente.shape[2], columna : columna + gradiente.shape[3]] += (
                    pesos[filtro, fila, columna] * gradiente[:, filtro]
                )
    return grad_pesos / n, grad_entrada


def _agrupar(mapa: np.ndarray) -> np.ndarray:
    n, filtros, alto, ancho = mapa.shape
    return mapa.reshape(n, filtros, alto // 2, 2, ancho // 2, 2).mean(axis=(3, 5))


def _agrupar_atras(gradiente: np.ndarray) -> np.ndarray:
    return np.repeat(np.repeat(gradiente / 4.0, 2, axis=2), 2, axis=3)


def _softmax(valores: np.ndarray) -> np.ndarray:
    ajustados = valores - valores.max(axis=1, keepdims=True)
    exponenciales = np.exp(ajustados)
    return exponenciales / exponenciales.sum(axis=1, keepdims=True)


class RedConvolucional:
    def __init__(self, semilla: int = 42, tamano: int = TAMANO, filtros: int = 4) -> None:
        lado = (tamano - 2) // 2
        if tamano < 4 or lado < 1 or filtros < 1:
            raise ValueError("El tamaño de la imagen no alcanza para la convolución.")
        rng = np.random.default_rng(semilla)
        self.tamano = tamano
        self.filtros = rng.normal(0.0, 0.1, (filtros, 3, 3))
        self.sesgo_conv = np.zeros(filtros)
        fan = filtros * lado * lado
        self.densa = rng.normal(0.0, 1.0 / np.sqrt(fan), (len(CLASES), fan))
        self.sesgo = np.zeros(len(CLASES))
        self._momentos = {nombre: np.zeros_like(valor) for nombre, valor in self._parametros().items()}
        self._varianzas = {nombre: np.zeros_like(valor) for nombre, valor in self._parametros().items()}
        self._paso = 0

    def _parametros(self) -> dict[str, np.ndarray]:
        return {
            "filtros": self.filtros,
            "sesgo_conv": self.sesgo_conv,
            "densa": self.densa,
            "sesgo": self.sesgo,
        }

    def _adelante(self, imagenes: np.ndarray) -> tuple[np.ndarray, dict]:
        convolucion = _conv(imagenes, self.filtros) + self.sesgo_conv[None, :, None, None]
        activacion = np.maximum(convolucion, 0.0)
        agrupado = _agrupar(activacion)
        plano = agrupado.reshape(len(imagenes), -1)
        logits = plano @ self.densa.T + self.sesgo
        return _softmax(logits), {"imagenes": imagenes, "convolucion": convolucion, "activacion": activacion, "plano": plano}

    def predecir(self, imagenes: np.ndarray) -> np.ndarray:
        probabilidades, _ = self._adelante(imagenes)
        return probabilidades.argmax(axis=1)

    def entrenar(self, imagenes: np.ndarray, etiquetas: np.ndarray, epocas: int = 12, lote: int = 16, lr: float = 0.01) -> None:
        for _ in range(epocas):
            orden = np.random.default_rng(self._paso + 1).permutation(len(imagenes))
            for inicio in range(0, len(imagenes), lote):
                indices = orden[inicio : inicio + lote]
                self._paso += 1
                self._actualizar(imagenes[indices], etiquetas[indices], lr)

    def _actualizar(self, imagenes: np.ndarray, etiquetas: np.ndarray, lr: float) -> None:
        probabilidades, cache = self._adelante(imagenes)
        n = len(imagenes)
        objetivo = np.zeros_like(probabilidades)
        objetivo[np.arange(n), etiquetas] = 1.0
        grad_logits = (probabilidades - objetivo) / n
        gradientes = {
            "densa": grad_logits.T @ cache["plano"],
            "sesgo": grad_logits.sum(axis=0),
        }
        grad_plano = grad_logits @ self.densa
        cantidad = self.filtros.shape[0]
        lado = cache["activacion"].shape[2] // 2
        grad_agrupado = grad_plano.reshape(cache["activacion"].shape[0], cantidad, lado, lado)
        grad_activacion = _agrupar_atras(grad_agrupado)
        grad_conv = grad_activacion * (cache["convolucion"] > 0)
        grad_filtros, _ = _conv_atras(cache["imagenes"], grad_conv, self.filtros)
        gradientes["filtros"] = grad_filtros
        gradientes["sesgo_conv"] = grad_conv.sum(axis=(0, 2, 3)) / n
        parametros = self._parametros()
        for nombre, gradiente in gradientes.items():
            self._momentos[nombre] = 0.9 * self._momentos[nombre] + 0.1 * gradiente
            self._varianzas[nombre] = 0.999 * self._varianzas[nombre] + 0.001 * gradiente * gradiente
            momento = self._momentos[nombre] / (1 - 0.9**self._paso)
            varianza = self._varianzas[nombre] / (1 - 0.999**self._paso)
            parametros[nombre] -= lr * momento / (np.sqrt(varianza) + 1e-8)

    def guardar(self, ruta: Path = RUTA_PESOS) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        np.savez(ruta, tamano=np.array([self.tamano]), **self._parametros())

    def cargar(self, ruta: Path = RUTA_PESOS) -> None:
        pesos = np.load(ruta)
        self.filtros = pesos["filtros"]
        self.sesgo_conv = pesos["sesgo_conv"]
        self.densa = pesos["densa"]
        self.sesgo = pesos["sesgo"]
        if "tamano" in pesos.files:
            self.tamano = int(pesos["tamano"][0])


def preparar_fotografia(contenido: bytes, tamano: int = TAMANO_FOTO) -> np.ndarray:
    with Image.open(io.BytesIO(contenido)) as imagen:
        gris = imagen.convert("L").resize((tamano, tamano))
        valores = np.asarray(gris, dtype=np.float32) / 255.0
        return (valores - valores.mean()) / (valores.std() + 1e-6)


def _fotos() -> dict[str, list[Path]]:
    fotos: dict[str, list[Path]] = {}
    for clase in CLASES:
        carpeta = CARPETA_FOTOS / clase
        encontradas = sorted(ruta for ruta in carpeta.glob("*") if ruta.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
        if len(encontradas) < 4:
            raise FileNotFoundError(
                "Faltan fotografías de hardware. Ejecuta python -m src.descargar_hardware."
            )
        fotos[clase] = encontradas
    return fotos


def _cargar_fotos(rutas: list[Path], etiquetas: list[int]) -> tuple[np.ndarray, np.ndarray]:
    imagenes = [preparar_fotografia(ruta.read_bytes()) for ruta in rutas]
    return np.stack(imagenes), np.array(etiquetas, dtype=np.int64)


def entrenar(guardar: bool = True, semilla: int = 42) -> dict:
    entrenamiento_rutas: list[Path] = []
    entrenamiento_y: list[int] = []
    prueba_rutas: list[Path] = []
    prueba_y: list[int] = []
    for indice, (clase, rutas) in enumerate(_fotos().items()):
        prueba_rutas.extend(rutas[-3:])
        prueba_y.extend([indice] * 3)
        entrenamiento_rutas.extend(rutas[:-3])
        entrenamiento_y.extend([indice] * (len(rutas) - 3))
    entrenamiento_x, etiquetas = _cargar_fotos(entrenamiento_rutas, entrenamiento_y)
    prueba_x, etiquetas_prueba = _cargar_fotos(prueba_rutas, prueba_y)
    volteadas = entrenamiento_x[:, :, ::-1]
    entrenamiento_x = np.concatenate([entrenamiento_x, volteadas])
    etiquetas = np.concatenate([etiquetas, etiquetas])
    red = RedConvolucional(semilla, tamano=TAMANO_FOTO, filtros=8)
    red.entrenar(entrenamiento_x, etiquetas, epocas=80, lote=8, lr=0.002)
    predichas = red.predecir(prueba_x)
    aciertos = float((predichas == etiquetas_prueba).mean())
    aciertos_entrenamiento = float((red.predecir(entrenamiento_x[: len(entrenamiento_rutas)]) == etiquetas[: len(entrenamiento_rutas)]).mean())
    reporte = {
        "generado_utc": datetime.now(timezone.utc).isoformat(),
        "arquitectura": "conv 3x3 de 8 filtros + relu + agrupacion + densa + softmax",
        "optimizador": "adam",
        "perdida": "entropia_cruzada",
        "clases": list(CLASES),
        "origen": "fotografias_wikimedia",
        "fotografias_reales": True,
        "tamano": TAMANO_FOTO,
        "ejemplos_entrenamiento": len(entrenamiento_rutas),
        "ejemplos_prueba": len(prueba_rutas),
        "accuracy_entrenamiento": aciertos_entrenamiento,
        "accuracy": aciertos,
        "prueba": [
            {"archivo": f"{ruta.parent.name}/{ruta.name}", "real": CLASES[real], "predicha": CLASES[int(predicha)]}
            for ruta, real, predicha in zip(prueba_rutas, etiquetas_prueba, predichas)
        ],
        "ejemplos": [f"{ruta.parent.name}/{ruta.name}" for ruta in prueba_rutas],
        "nota": (
            "Entrenada con fotografías de Wikimedia Commons. Licencias en data/hardware/manifiesto.csv. "
            "El conjunto es pequeño y varias fotos muestran el mismo objeto, así que esta exactitud "
            "no describe hardware arbitrario. La salida softmax no está calibrada."
        ),
    }
    if guardar:
        red.guardar()
        RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
        RUTA_REPORTE.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    return reporte


def _red_entrenada() -> RedConvolucional:
    if not RUTA_PESOS.is_file():
        raise FileNotFoundError("No está entrenada la CNN. Ejecuta python -m src.cnn_hardware.")
    pesos = np.load(RUTA_PESOS)
    tamano = int(pesos["tamano"][0]) if "tamano" in pesos.files else TAMANO
    red = RedConvolucional(tamano=tamano)
    red.cargar()
    return red


def clasificar_imagen(contenido: bytes) -> dict:
    red = _red_entrenada()
    imagen = preparar_fotografia(contenido, red.tamano)
    salida = red._adelante(imagen[None, :])[0][0]
    indice = int(salida.argmax())
    return {
        "clase_predicha": CLASES[indice],
        "salida_softmax": {clase: float(salida[posicion]) for posicion, clase in enumerate(CLASES)},
        "origen": "fotografia",
        "nota": "La salida softmax no está calibrada. No es un porcentaje de confianza.",
    }


def clasificar_ejemplo(relativo: str) -> dict:
    clase, separador, nombre = relativo.partition("/")
    if separador != "/" or clase not in CLASES or Path(nombre).name != nombre:
        raise ValueError("Esa fotografía no está en el conjunto.")
    ruta = (CARPETA_FOTOS / clase / nombre).resolve()
    if CARPETA_FOTOS.resolve() not in ruta.parents or not ruta.is_file():
        raise ValueError("Esa fotografía no está en el conjunto.")
    datos = clasificar_imagen(ruta.read_bytes())
    datos["archivo"] = f"{clase}/{nombre}"
    return datos


if __name__ == "__main__":
    print(json.dumps(entrenar(guardar=True), ensure_ascii=False))
