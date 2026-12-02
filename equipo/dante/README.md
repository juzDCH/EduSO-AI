# Dante — IA y tutor (parte cerrada, con mejoras pendientes)

**Rama:** `feature/dante-ia`
**Puntaje de rúbrica que cubre:** Calidad del modelo (15), Preprocesamiento y datos (10), parte de Enfoque didáctico (20).

## Estado actual (27/11/2026)

Esta parte ya está integrada en `main`:

- Dataset propio de **360 preguntas** educativas (72 por tema) + **72 ejemplos de rechazo** + **27 sondas** para el umbral.
- Preprocesamiento reproducible (tildes, mayúsculas, puntuación, espacios), visible en el tutor y en `reports/muestra_preprocesamiento.csv`.
- Modelo TF-IDF (palabras + caracteres) + Regresión Logística, comparado contra la variante de solo palabras.
- Validación cruzada 5 pliegues: **F1 macro 0.886 ± 0.023**. Holdout: accuracy **0.943**, F1 **0.943**. El modelo elegido es SVM lineal.
- Umbral **0.50**: cobertura 86.7 %, acierto 95.2 % y 7.4 % de aceptación de sondas fuera de tema.
- Ejemplos añadidos para separar kernel/archivos, memoria/procesos y comandos/archivos. La pila de un proceso quedó etiquetada como memoria.
- Servicio del tutor con validación de entrada y respuesta de rechazo para temas ajenos.
- 38 pruebas automáticas del repositorio y ficha del modelo en `docs/MODELO.md`.

## Qué queda por mejorar (no bloquea la entrega)

1. Confirmar con el equipo el mapeo U1–U5 (`docs/UNIDADES.md`) y ajustar los nombres de los temas si el programa oficial usa otros. El programa no está en el repositorio: el mapeo sigue tentativo.
2. Reemplazar o ampliar ejemplos cuando haya preguntas reales de estudiantes; volver a entrenar y comparar métricas.
3. Mantener `docs/MODELO.md` actualizado si cambian datos, modelo o umbral.

## Comandos

```powershell
python -m src.train
python -m unittest discover -s tests -v
python -m src.cli "¿Qué es un proceso?"
```

`python -m src.train` regenera el modelo y todos los artefactos de `reports/`; no escribir métricas a mano.

## Cómo trabajar una mejora

```powershell
git switch main
git pull origin main
git switch -c feature/dante-ia
# ... mejorar datos/modelo ...
python -m src.train
python -m unittest discover -s tests -v
git add data/ src/ reports/ docs/
git commit -m "feat(modelo): mejora dataset y metricas"
git push -u origin feature/dante-ia
```

Abre un Pull Request a `main`.

## Prompt para tu IA

Copia el contenido de [`PROMPT.md`](PROMPT.md). Versión corta:

> Revisa la parte de IA de EduSO AI siguiendo `PROMPT.md`. Amplía el dataset solo con ejemplos reales o justificados, reentrena con `python -m src.train`, compara métricas y actualiza `docs/MODELO.md`. No inventes resultados ni afirmes unidades curriculares sin confirmarlas.
