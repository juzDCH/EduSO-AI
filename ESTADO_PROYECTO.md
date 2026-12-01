# Estado actual de EduSO AI

**Actualizado:** 01/12/2026 · Los cinco módulos están en la aplicación. Quedan el programa oficial U1–U5, una sesión autorizada con un estudiante y la exposición en vivo.

## Por integrante

| Responsable | Ya tenemos | Falta para cerrar su parte | Estado |
| --- | --- | --- | --- |
| **Dante** | Dataset de 360 preguntas + 72 ejemplos de rechazo; preprocesamiento visible en el tutor; TF-IDF + Regresión Logística; comparación de modelos; validación cruzada y holdout; umbral 0.35; ejemplos que separan las confusiones del holdout; modelo, reportes y ficha en `docs/MODELO.md`; pruebas. | Confirmar U1–U5 con el programa oficial; ampliar cuando haya preguntas reales de estudiantes. | **Cerrada la base** |
| **Antonio** | App Streamlit con Inicio, cinco temas, exploración, tutor, procesos, memoria, terminal y retos. Cada pantalla usa el módulo del catálogo. | — | **Integrada** |
| **Marco** | Simulador de procesos con transiciones e historial; RAM ficticia de 100 MB; pruebas; catálogo en `listo=True`. | — | **Listo** |
| **Nicol** | Terminal ficticia (`pwd`, `ls`, `cd`, `mkdir`, `touch`, `clear`) y retos con puntaje; pruebas; catálogo en `listo=True`; pantallas conectadas. | — | **Listo** |
| **Edwin** | Guías `docs/INSTALACION.md`, `docs/DEMOSTRACION.md` y `docs/VALIDACION.md`. En este equipo: Python 3.14.7, 38 pruebas correctas y el tutor responde por consola. | Repetir la instalación en un entorno vacío con Python 3.11 o 3.12; confirmar U1–U5 con el programa oficial; realizar la sesión con un estudiante; hacer la exposición. | **Entrega documentada** |

## Métricas y evidencias

- **Dataset:** 432 ejemplos (360 educativos balanceados + 72 de rechazo). Requisito del hackathon: mínimo 50.
- **Modelo:** TF-IDF de palabras + caracteres y Regresión Logística.
- **Validación cruzada (5 pliegues):** F1 macro **0.881 ± 0.014**, accuracy **0.880**.
- **Holdout (87 ejemplos):** accuracy **0.920**, precision macro **0.925**, recall macro **0.921**, F1 macro **0.920**.
- **Umbral 0.35:** cobertura 88.1 %, acierto 94.6 % entre respondidas, 7.4 % de aceptación de sondas fuera de tema.
- Detalle en `reports/metricas.json`, `reports/umbral.csv`, `reports/matriz_confusion.csv` y `docs/MODELO.md`.

## Revisión técnica

- **Entrenamiento:** ejecutado con `python -m src.train`; modelo y artefactos regenerados.
- **Pruebas automáticas:** 38 pruebas en `tests/`; todas correctas.
- **App Streamlit:** recorrido de inicio, tema, tutor, procesos, memoria, terminal y retos. El guion está en `docs/DEMOSTRACION.md`.
- **Integración de los cinco módulos:** tutor, procesos, memoria, terminal y retos están en la interfaz.
- **Unidades U1–U5:** pendientes de confirmar con el programa oficial; mapeo tentativo en `docs/UNIDADES.md`.
- **Validación con estudiante:** pendiente; no hay resultados ni testimonios.

## Rúbrica

La revisión criterio por criterio está en [`docs/RUBRICA.md`](docs/RUBRICA.md). Resumen: modelo, datos, repositorio e interfaz de los cinco módulos están cubiertos; enfoque didáctico e integración de unidades siguen parciales hasta la validación con un estudiante y la confirmación de U1–U5; exposición fuera de alcance por ahora.

## Siguiente orden recomendado

1. **Edwin** consigue el programa oficial U1–U5, hace la sesión autorizada con un estudiante y presenta con `docs/DEMOSTRACION.md`.
2. **Dante** amplía el dataset cuando haya preguntas reales de estudiantes y mantiene la ficha del modelo. El mapeo U1–U5 sigue tentativo.

## Reparto del avance

- **Hecho:** IA/tutor, frontend, procesos, memoria, terminal, retos, pruebas, guion de demo y protocolo de validación.
- **Pendiente:** instalación en un entorno vacío, confirmación de U1–U5, sesión con un estudiante y exposición.
