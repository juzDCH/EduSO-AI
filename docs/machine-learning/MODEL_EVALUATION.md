# Evaluación del modelo

Las cifras no se copian aquí para no duplicarlas a mano. Se leen de `reports/metricas.json`, generado por `python -m src.train`.

El protocolo compara, con la misma semilla y el mismo holdout:

- TF-IDF de palabras y regresión logística.
- TF-IDF híbrido y regresión logística.
- TF-IDF híbrido y Naive Bayes multinomial.
- TF-IDF híbrido y SVM lineal calibrado.

La selección usa la media de F1 macro en validación cruzada. El SVM es el elegido. Su puntuación sale de `CalibratedClassifierCV`; la interfaz la llama puntuación del clasificador, no confianza de dominio del estudiante.

La matriz está en `reports/matriz_confusion.csv`. El umbral está en `reports/umbral.csv`. La ficha narrativa está en `docs/MODELO.md`.

## Redes adicionales

No sustituyen al tutor. Las cifras salen de su propio entrenamiento:

- `reports/red_neuronal.json`: red densa sobre el mismo corpus. Holdout accuracy 0.885 y F1 macro 0.886. No clasifica el nivel del estudiante.
- `reports/cnn_hardware.json`: fotografías de Wikimedia Commons, 36 de entrenamiento y 12 apartadas. Accuracy de entrenamiento 1.0. Accuracy en las fotos apartadas 0.417 (5 de 12). No sustituye al tutor y no describe hardware arbitrario.
- `reports/rnn_intenciones.json`: accuracy 0.230 y F1 macro 0.220. La red recurrente no alcanza al SVM y no modela la conducta del estudiante.

