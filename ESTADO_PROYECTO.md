# Estado actual de EduSO AI

**Actualizado:** 01/12/2026 · Los cinco módulos están en Streamlit y también en la interfaz Next.js. Quedan el programa oficial U1–U5, una sesión autorizada con un estudiante y la exposición en vivo.

## Por integrante

| Responsable | Ya tenemos | Falta para cerrar su parte | Estado |
| --- | --- | --- | --- |
| **Dante** | Dataset de 360 preguntas + 72 ejemplos de rechazo; preprocesamiento; comparación de regresión logística, Naive Bayes y SVM; modelo elegido SVM lineal con TF-IDF híbrido; umbral 0.50; reportes y ficha en `docs/MODELO.md`. | Confirmar U1–U5 con el programa oficial; ampliar cuando haya preguntas reales de estudiantes. | **Cerrada la base** |
| **Antonio** | App Streamlit con Inicio, cinco temas, exploración, tutor, procesos, memoria, terminal y retos. Cada pantalla usa el módulo del catálogo. | — | **Integrada** |
| **Marco** | Simulador de procesos con transiciones e historial; RAM ficticia de 100 MB; pruebas; catálogo en `listo=True`. | — | **Listo** |
| **Nicol** | Terminal ficticia (help, pwd, ls, cd, mkdir, touch, cat, echo, cp, mv, rm, whoami, ps, top, free, df, kill, history, clear) y retos con puntaje; pruebas; catálogo en `listo=True`; pantallas conectadas. | — | **Listo** |
| **Edwin** | Guías `docs/INSTALACION.md`, `docs/DEMOSTRACION.md` y `docs/VALIDACION.md`. En este equipo: Python 3.14.7, 38 pruebas correctas y el tutor responde por consola. | Repetir la instalación en un entorno vacío con Python 3.11 o 3.12; confirmar U1–U5 con el programa oficial; realizar la sesión con un estudiante; hacer la exposición. | **Entrega documentada** |

## Métricas y evidencias

- **Dataset:** 432 ejemplos (360 educativos balanceados + 72 de rechazo). Requisito del hackathon: mínimo 50.
- **Modelo elegido:** TF-IDF de palabras y caracteres con SVM lineal calibrado.
- **Validación cruzada (5 pliegues):** F1 macro **0.886 ± 0.023**, accuracy **0.884**. Modelo elegido: TF-IDF híbrido + SVM lineal.
- **Holdout (87 ejemplos):** accuracy **0.943**, precision macro **0.946**, recall macro **0.944**, F1 macro **0.943**.
- **Umbral 0.50:** cobertura 86.7 %, acierto 95.2 % entre respondidas, 7.4 % de aceptación de sondas fuera de tema.
- Comparación real, de mayor a menor F1: SVM 0.886, regresión logística híbrida 0.881, Naive Bayes 0.860, regresión logística solo palabras 0.851.
- Detalle en `reports/metricas.json`, `reports/umbral.csv`, `reports/matriz_confusion.csv` y `docs/MODELO.md`.

## Revisión técnica

- **Entrenamiento:** ejecutado con `python -m src.train`; modelo y artefactos regenerados.
- **Pruebas automáticas:** 69 pruebas en `tests/`; todas correctas.
- **App Streamlit:** recorrido de inicio, tema, tutor, procesos, memoria, terminal y retos. El guion está en `docs/DEMOSTRACION.md`.
- **Next.js:** `apps/web` consume `apps/api`. Hay once lecciones, cinco misiones, un explorador de arquitectura con escena WebGL (órbita, zoom, selección, vista explosionada, capa de software, modelos locales CC0 de placa, CPU, RAM y SSD, y una trayectoria didáctica CPU–RAM–SSD) y la vista isométrica anterior como alternativa. Esos mismos archivos se ven en la misión, los procesos, la planificación y la memoria, teñidos con el estado de cada pantalla; si un archivo no carga, la pieza vuelve a su caja, procesos con las transiciones válidas a la vista, planificación con Gantt y reloj lógico, memoria con primer hueco, fragmentación externa y una memoria virtual aparte de 6 páginas y 4 marcos, terminal, logros, analítica y el panel del modelo. La escena lee la misión de recuperación y finalizar un proceso cambia esa misma sesión. El tutor añade enlaces de vista por una regla fija, separados de la clasificación. No hay medición de FPS. Además hay una red neuronal, una CNN entrenada con fotografías de hardware y una red recurrente; ninguna sustituye al tutor SVM ni se presenta como dominio de estudiantes.
- **Persistencia:** SQLite guarda el progreso de la sesión. MySQL se usa solo si el servidor responde. El ingreso de demostración no reemplaza la sesión anónima.
- **Integración de los cinco módulos:** tutor, procesos, memoria, terminal y retos están en la interfaz.
- **Unidades U1–U5:** pendientes de confirmar con el programa oficial; mapeo tentativo en `docs/UNIDADES.md`.
- **Validación con estudiante:** pendiente; no hay resultados ni testimonios.

## Rúbrica

La revisión criterio por criterio está en [`docs/RUBRICA.md`](docs/RUBRICA.md). Resumen: modelo, datos, repositorio e interfaz de los cinco módulos están cubiertos; enfoque didáctico e integración de unidades siguen parciales hasta la validación con un estudiante y la confirmación de U1–U5; exposición fuera de alcance por ahora.

## Siguiente orden recomendado

1. **Edwin** consigue el programa oficial U1–U5, hace la sesión autorizada con un estudiante y presenta con `docs/DEMOSTRACION.md`.
2. **Dante** amplía el dataset cuando haya preguntas reales de estudiantes y mantiene la ficha del modelo. El mapeo U1–U5 sigue tentativo.

## Reparto del avance

- **Hecho:** IA/tutor, frontend Streamlit, frontend Next.js, API, procesos, memoria, terminal, retos, cinco misiones, planificación, pruebas y guías.
- **Pendiente:** instalación en un entorno vacío, confirmación de U1–U5, sesión con un estudiante y exposición.
