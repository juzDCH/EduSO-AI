# Modelo del tutor — ficha técnica

## 1. Objetivo

Clasificar una pregunta escrita por un estudiante de primer semestre en uno de los cinco temas de Sistemas Operativos que cubre el tutor: **procesos, memoria, kernel, comandos y archivos**. Una sexta clase, `otros`, permite rechazar preguntas ajenas a la materia en lugar de responder algo incorrecto.

El modelo **no genera texto**: reconoce el tema y el contenido educativo se sirve desde `src/knowledge_base.py`, que es revisable sin reentrenar.

## 2. Datos

| Conjunto | Archivo | Ejemplos | Uso |
| --- | --- | --- | --- |
| Preguntas educativas | `data/dataset.csv` | 360 (72 por tema) | Entrenamiento y evaluación |
| Ejemplos de rechazo | `data/ejemplos_fuera_de_tema.csv` | 72 | Clase `otros` |
| Sondas fuera de tema | `data/sondas_fuera_de_tema.csv` | 27 | Solo evaluación del umbral; nunca se entrenan |

Total de entrenamiento y evaluación: **432 ejemplos**, seis clases balanceadas (72 cada una). Requisito académico del hackathon: mínimo 50 ejemplos; se supera ampliamente.

Se añadieron ejemplos para separar las confusiones del holdout anterior (kernel frente a archivos, memoria frente a procesos, comandos frente a archivos). Una etiqueta se corrigió: «¿Qué contiene la pila de un proceso?» pasó de procesos a memoria, porque la pila es una región de memoria y el dataset ya etiquetaba «pila o stack» así. El conteo se equilibró de nuevo en 72 por clase.

El dataset es propio, escrito para el proyecto. No proviene de una fuente externa ni de preguntas reales de estudiantes, por lo que las métricas son internas.

## 3. Preprocesamiento

`src/preprocess.py` aplica a cada pregunta:

1. Normalización Unicode NFKD y eliminación de tildes.
2. Minúsculas.
3. Eliminación de todo lo que no sea letra o número (signos de interrogación, comas, etc.).
4. Colapso de espacios.

No se eliminan palabras vacías porque frases cortas como “qué es” aportan contexto. Ejemplos de las seis clases en `reports/muestra_preprocesamiento.csv`. En la pantalla del tutor, el bloque «Cómo prepara el modelo tu pregunta» muestra la pregunta original y el texto normalizado.

## 4. Modelo

- **Vectorización:** TF-IDF de palabras (unigramas y bigramas, `sublinear_tf`) + TF-IDF de fragmentos de caracteres (`char_wb`, 3 a 5), con peso 1.0 y 0.7 respectivamente.
- **Clasificador:** Regresión Logística multinomial, `class_weight="balanced"`, `C=4`, semilla 42.
- **Justificación:** con pocos ejemplos, TF-IDF + Regresión Logística es rápido, reproducible, entrega probabilidades y permite inspeccionar los pesos por tema. La bolsa de palabras captura términos técnicos y los n-gramas de caracteres toleran variaciones de escritura (por ejemplo, tildes o errores leves). Se comparó contra la variante solo de palabras:

| Modelo | F1 macro (CV 5) | Desviación | Accuracy (CV 5) |
| --- | --- | --- | --- |
| TF-IDF palabras + caracteres + LR | **0.881** | 0.014 | 0.880 |
| TF-IDF palabras + LR | 0.851 | 0.016 | 0.850 |

Resultados reproducibles en `reports/comparacion_modelos.csv`.

## 5. Evaluación

Protocolo: división estratificada 80/20 con semilla 42 para el holdout, y validación cruzada estratificada de 5 pliegues sobre los 432 ejemplos. El modelo que se guarda se reentrena con todos los datos después de medir.

| Métrica | Holdout (87 ejemplos) | Validación cruzada (5 pliegues) |
| --- | --- | --- |
| Accuracy | 0.920 | 0.880 |
| Precision macro | 0.925 | — |
| Recall macro | 0.921 | — |
| F1 macro | 0.920 | **0.881 ± 0.014** |

Matriz de confusión en `reports/matriz_confusion.csv`; errores del holdout en `reports/errores_holdout.csv`; reporte por clase dentro de `reports/metricas.json`.

## 6. Umbral de confianza

Cada predicción devuelve la probabilidad máxima. El tutor responde solo si la clase no es `otros` y la confianza alcanza el umbral.

El análisis con probabilidades fuera de pliegue y con las 27 sondas externas está en `reports/umbral.csv`:

| Umbral | Cobertura de preguntas educativas | Acierto entre respondidas | Aceptación de fuera de tema |
| --- | --- | --- | --- |
| 0.30 | 91.4 % | 93.6 % | 14.8 % |
| **0.35** | **88.1 %** | **94.6 %** | **7.4 %** |
| 0.40 | 85.8 % | 94.5 % | 7.4 % |

Se mantiene **0.35**: es el menor umbral que conserva al menos 85 % de cobertura, más de 90 % de acierto entre las preguntas que responde y como máximo 10 % de aceptación de sondas. Subir el umbral hasta dejar la aceptación en 0 % (0.55) baja la cobertura a 73.9 %, por debajo de ese criterio.

El 7.4 % son 2 de 27 sondas, las dos de programación añadidas en esta revisión («¿Qué es un algoritmo de ordenamiento?» y «¿Cómo declaro una variable en programación?»). Las 23 sondas originales siguen rechazadas. El valor es configurable en `ServicioTutor(umbral_confianza=...)`. La confianza **no está calibrada formalmente**: es la probabilidad del clasificador, no una garantía de acierto.

## 7. Limitaciones y uso responsable

- Dataset propio y pequeño; el holdout tiene 87 ejemplos y varía con la semilla.
- Tras añadir ejemplos contrastivos, el holdout dejó 7 errores de 87. Ya no se concentran en kernel/archivos ni en memoria/procesos. Los que quedan son fronteras sueltas: demonio, POSIX, swap, núcleo híbrido, planificación y un comando que menciona un proceso.
- El modelo no “entiende” el lenguaje: reconoce patrones de palabras. Una pregunta muy distinta a las del dataset puede quedar fuera o recibir un tema equivocado.
- No es una IA generativa y no debe presentarse como tal.
- No se ha validado con estudiantes; no hay evidencia de mejora de aprendizaje.
- El mapeo de temas a unidades U1–U5 está pendiente de confirmación (`docs/UNIDADES.md`).

## 8. Reproducibilidad

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.train
python -m unittest discover -s tests -v
```

`python -m src.train` regenera el modelo y **todos** los artefactos de `reports/`; no se escriben métricas a mano.
