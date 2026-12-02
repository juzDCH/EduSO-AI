"""Red neuronal para clasificar la intención de una pregunta.

Arquitectura: TF-IDF, capa oculta totalmente conectada, ReLU, salida softmax,
entropía cruzada y Adam. Lo entrena scikit-learn con retropropagación.

No clasifica el dominio del estudiante. No hay etiquetas BEGINNER,
INTERMEDIATE ni ADVANCED recogidas de alumnos, así que ese modelo no se entrena.
"""

from __future__ import annotations

import platform

platform._wmi = None

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier

from src.train import RANDOM_STATE, cargar_datos, construir_vectorizador
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
RUTA_MODELO = ROOT / "models" / "red_neuronal.joblib"
RUTA_REPORTE = ROOT / "reports" / "red_neuronal.json"


def construir_red() -> Pipeline:
    return Pipeline(
        [
            ("vectorizador", construir_vectorizador(usar_caracteres=True)),
            (
                "clasificador",
                MLPClassifier(
                    hidden_layer_sizes=(64, 32),
                    activation="relu",
                    solver="adam",
                    max_iter=200,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def entrenar(guardar: bool = True) -> dict:
    datos = cargar_datos()
    entrenamiento, prueba = train_test_split(
        datos,
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=datos["intencion"],
    )
    red = construir_red()
    red.fit(entrenamiento["pregunta"], entrenamiento["intencion"])
    predicciones = red.predict(prueba["pregunta"])
    reales = prueba["intencion"]
    reporte = {
        "generado_utc": datetime.now(timezone.utc).isoformat(),
        "arquitectura": "tfidf + densa(64) + relu + densa(32) + relu + softmax",
        "optimizador": "adam",
        "perdida": "entropia_cruzada",
        "semilla": RANDOM_STATE,
        "ejemplos_entrenamiento": int(len(entrenamiento)),
        "ejemplos_prueba": int(len(prueba)),
        "accuracy": float(accuracy_score(reales, predicciones)),
        "precision_macro": float(precision_score(reales, predicciones, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(reales, predicciones, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(reales, predicciones, average="macro", zero_division=0)),
        "f1_weighted": float(f1_score(reales, predicciones, average="weighted", zero_division=0)),
        "clases": sorted(datos["intencion"].unique().tolist()),
        "dominio_conceptual": "no_entrenado",
        "nota": (
            "Esta red clasifica la intención de la pregunta sobre el corpus del proyecto. "
            "No estima si un estudiante es principiante, intermedio o avanzado: no hay etiquetas de alumnos."
        ),
    }
    if guardar:
        RUTA_MODELO.parent.mkdir(parents=True, exist_ok=True)
        RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(red, RUTA_MODELO)
        RUTA_REPORTE.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    return reporte


if __name__ == "__main__":
    resultado = entrenar(guardar=True)
    print(json.dumps({clave: resultado[clave] for clave in ("accuracy", "f1_macro", "nota")}, ensure_ascii=False))
