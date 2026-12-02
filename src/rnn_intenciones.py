"""RNN sobre la secuencia de caracteres de las preguntas del corpus.

Es una red recurrente de Elman: estado oculto, tangente hiperbólica,
retropropagación en el tiempo, softmax y Adam. No es un modelo del
comportamiento del estudiante ni de sus comandos: solo ve el texto de las
preguntas ya etiquetadas del dataset.
"""

from __future__ import annotations

import platform

platform._wmi = None

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from src.train import RANDOM_STATE, cargar_datos

ROOT = Path(__file__).resolve().parents[1]
RUTA_PESOS = ROOT / "models" / "rnn_intenciones.npz"
RUTA_REPORTE = ROOT / "reports" / "rnn_intenciones.json"
LARGO = 40
OCULTO = 24


def _vocabulario(textos: list[str]) -> dict[str, int]:
    caracteres = sorted({caracter for texto in textos for caracter in texto.lower()})
    return {caracter: indice + 1 for indice, caracter in enumerate(caracteres)}


def _codificar(textos: list[str], vocabulario: dict[str, int]) -> np.ndarray:
    matriz = np.zeros((len(textos), LARGO), dtype=np.int64)
    for fila, texto in enumerate(textos):
        for columna, caracter in enumerate(texto.lower()[:LARGO]):
            matriz[fila, columna] = vocabulario.get(caracter, 0)
    return matriz


class RedRecurrente:
    def __init__(self, vocabulario: int, clases: int, semilla: int = RANDOM_STATE) -> None:
        rng = np.random.default_rng(semilla)
        self.vocabulario = vocabulario
        escala = 0.1
        self.w_xh = rng.normal(0.0, escala, (OCULTO, vocabulario))
        self.w_hh = rng.normal(0.0, escala, (OCULTO, OCULTO))
        self.b_h = np.zeros(OCULTO)
        self.w_hy = rng.normal(0.0, escala, (clases, OCULTO))
        self.b_y = np.zeros(clases)
        self._momentos = {nombre: np.zeros_like(valor) for nombre, valor in self._parametros().items()}
        self._varianzas = {nombre: np.zeros_like(valor) for nombre, valor in self._parametros().items()}
        self._paso = 0

    def _parametros(self) -> dict[str, np.ndarray]:
        return {"w_xh": self.w_xh, "w_hh": self.w_hh, "b_h": self.b_h, "w_hy": self.w_hy, "b_y": self.b_y}

    def _adelante(self, indices: np.ndarray) -> tuple[np.ndarray, list[np.ndarray], np.ndarray]:
        n = len(indices)
        longitudes = np.maximum((indices > 0).sum(axis=1), 1)
        oculto = np.zeros((n, OCULTO))
        estados = [oculto]
        for tiempo in range(indices.shape[1]):
            entrada = np.zeros((n, self.vocabulario))
            entrada[np.arange(n), indices[:, tiempo]] = 1.0
            oculto = np.tanh(entrada @ self.w_xh.T + oculto @ self.w_hh.T + self.b_h)
            estados.append(oculto)
        apilados = np.stack(estados[1:], axis=0)
        final = apilados[longitudes - 1, np.arange(n)]
        valores = final @ self.w_hy.T + self.b_y
        ajustados = valores - valores.max(axis=1, keepdims=True)
        exponenciales = np.exp(ajustados)
        return exponenciales / exponenciales.sum(axis=1, keepdims=True), estados, longitudes

    def predecir(self, indices: np.ndarray) -> np.ndarray:
        probabilidades, _, _ = self._adelante(indices)
        return probabilidades.argmax(axis=1)

    def entrenar(self, indices: np.ndarray, etiquetas: np.ndarray, epocas: int = 8, lote: int = 32, lr: float = 0.01) -> None:
        for epoca in range(epocas):
            orden = np.random.default_rng(epoca).permutation(len(indices))
            for inicio in range(0, len(indices), lote):
                seleccion = orden[inicio : inicio + lote]
                self._paso += 1
                self._actualizar(indices[seleccion], etiquetas[seleccion], lr)

    def _actualizar(self, indices: np.ndarray, etiquetas: np.ndarray, lr: float) -> None:
        probabilidades, estados, longitudes = self._adelante(indices)
        n, pasos = indices.shape
        objetivo = np.zeros_like(probabilidades)
        objetivo[np.arange(n), etiquetas] = 1.0
        grad_salida = (probabilidades - objetivo) / n
        apilados = np.stack(estados[1:], axis=0)
        final = apilados[longitudes - 1, np.arange(n)]
        gradientes = {
            "w_hy": grad_salida.T @ final,
            "b_y": grad_salida.sum(axis=0),
            "w_xh": np.zeros_like(self.w_xh),
            "w_hh": np.zeros_like(self.w_hh),
            "b_h": np.zeros_like(self.b_h),
        }
        grad_desde_perdida = grad_salida @ self.w_hy
        grad_oculto = np.zeros((n, OCULTO))
        for tiempo in range(pasos - 1, -1, -1):
            es_final = ((longitudes - 1) == tiempo)[:, None]
            grad_oculto = np.where(es_final, grad_desde_perdida, grad_oculto)
            activo = (tiempo < longitudes)[:, None]
            crudo = grad_oculto * (1 - estados[tiempo + 1] ** 2) * activo
            entrada = np.zeros((n, self.vocabulario))
            entrada[np.arange(n), indices[:, tiempo]] = 1.0
            gradientes["w_xh"] += crudo.T @ entrada
            gradientes["w_hh"] += crudo.T @ estados[tiempo]
            gradientes["b_h"] += crudo.sum(axis=0)
            grad_oculto = crudo @ self.w_hh
        parametros = self._parametros()
        for nombre, gradiente in gradientes.items():
            np.clip(gradiente, -5, 5, out=gradiente)
            self._momentos[nombre] = 0.9 * self._momentos[nombre] + 0.1 * gradiente
            self._varianzas[nombre] = 0.999 * self._varianzas[nombre] + 0.001 * gradiente * gradiente
            momento = self._momentos[nombre] / (1 - 0.9**self._paso)
            varianza = self._varianzas[nombre] / (1 - 0.999**self._paso)
            parametros[nombre] -= lr * momento / (np.sqrt(varianza) + 1e-8)

    def guardar(self, ruta: Path, vocabulario: dict[str, int], clases: list[str]) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            ruta,
            **self._parametros(),
            caracteres=np.array(list(vocabulario.keys())),
            indices=np.array(list(vocabulario.values())),
            clases=np.array(clases),
        )


def entrenar(guardar: bool = True, epocas: int = 20) -> dict:
    datos = cargar_datos()
    entrenamiento, prueba = train_test_split(
        datos,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=datos["intencion"],
    )
    vocabulario = _vocabulario(entrenamiento["pregunta"].tolist())
    clases = sorted(datos["intencion"].unique().tolist())
    indice_clase = {clase: posicion for posicion, clase in enumerate(clases)}
    red = RedRecurrente(len(vocabulario) + 1, len(clases))
    red.entrenar(
        _codificar(entrenamiento["pregunta"].tolist(), vocabulario),
        np.array([indice_clase[valor] for valor in entrenamiento["intencion"]]),
        epocas=epocas,
    )
    predichas = red.predecir(_codificar(prueba["pregunta"].tolist(), vocabulario))
    reales = np.array([indice_clase[valor] for valor in prueba["intencion"]])
    reporte = {
        "generado_utc": datetime.now(timezone.utc).isoformat(),
        "arquitectura": f"entrada de caracter + recurrente({OCULTO}) + tanh + softmax",
        "retropropagacion": "bptt",
        "optimizador": "adam",
        "perdida": "entropia_cruzada",
        "semilla": RANDOM_STATE,
        "epocas": epocas,
        "ejemplos_entrenamiento": int(len(entrenamiento)),
        "ejemplos_prueba": int(len(prueba)),
        "accuracy": float(accuracy_score(reales, predichas)),
        "f1_macro": float(f1_score(reales, predichas, average="macro", zero_division=0)),
        "clases": clases,
        "modela_comportamiento_del_estudiante": False,
        "nota": (
            "La red lee la secuencia de caracteres de las preguntas del corpus. "
            "No modela comandos ni la conducta de un estudiante."
        ),
    }
    if guardar:
        red.guardar(RUTA_PESOS, vocabulario, clases)
        RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
        RUTA_REPORTE.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    return reporte


def clasificar_pregunta(pregunta: str) -> dict:
    if not RUTA_PESOS.is_file():
        raise FileNotFoundError("No está entrenada la red recurrente. Ejecuta python -m src.rnn_intenciones.")
    pesos = np.load(RUTA_PESOS, allow_pickle=False)
    vocabulario = {str(caracter): int(indice) for caracter, indice in zip(pesos["caracteres"], pesos["indices"])}
    clases = [str(clase) for clase in pesos["clases"]]
    red = RedRecurrente(len(vocabulario) + 1, len(clases))
    red.w_xh = pesos["w_xh"]
    red.w_hh = pesos["w_hh"]
    red.b_h = pesos["b_h"]
    red.w_hy = pesos["w_hy"]
    red.b_y = pesos["b_y"]
    prediccion = int(red.predecir(_codificar([pregunta], vocabulario))[0])
    return {
        "intencion": clases[prediccion],
        "modela_comportamiento_del_estudiante": False,
        "nota": "Clasificación de la secuencia de caracteres. No describe al estudiante.",
    }


if __name__ == "__main__":
    print(json.dumps({clave: entrenar()[clave] for clave in ("accuracy", "f1_macro", "nota")}, ensure_ascii=False))
