# Dataset

El corpus está en `data/` y se describe con cifras en `docs/MODELO.md` y `reports/metricas.json`.

- 432 filas: 72 por cada clase educativa y 72 de `otros`.
- Clases: procesos, memoria, kernel, comandos, archivos, otros.
- Idioma: español, con formulaciones de estudiante principiante.
- Origen: elaborado para el proyecto. No es un registro de una sesión con estudiantes.
- 27 sondas fuera del entrenamiento, usadas solo para el umbral.

El preprocesamiento (`src/preprocess.py`) quita tildes y puntuación, pasa a minúsculas y conserva números. No borra palabras vacías. La muestra antes/después está en `reports/muestra_preprocesamiento.csv`.

La taxonomía en inglés del enunciado maestro no se aplicó: cambiar las etiquetas exigiría reentrenar y reescribir la base de conocimiento. Las etiquetas actuales son las que el modelo y el tutor comparten.
