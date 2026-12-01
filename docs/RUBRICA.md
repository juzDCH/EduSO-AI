# Revisión de la rúbrica del hackathon

**Proyecto:** EduSO AI — tutor de Sistemas Operativos con IA
**Asignatura:** Tecnologías Emergentes II (TEM2T7) — Unidad 5 (NLP y Aplicaciones)
**Fecha de esta revisión:** 27/11/2026
**Alcance:** se revisan los criterios 1 a 5, 7 y 8. La **exposición (criterio 6) queda fuera de esta revisión** por decisión del equipo; se prepara más adelante.

## Estado general

**Avance de implementación:** tutor, procesos, memoria, terminal y retos están en la aplicación. Hay guion de demo y protocolo de validación. Siguen abiertos la sesión con un estudiante, la confirmación de U1–U5 y la exposición en vivo.

| # | Criterio | Pts | Estado | Evidencia en el repositorio | Qué falta y quién |
| --- | --- | --- | --- | --- | --- |
| 1 | Enfoque didáctico | 20 | **Parcial — base sólida** | Tutor con explicación, analogía, ejemplo y pregunta de comprobación; cinco temas de primer semestre; contenido revisable en `src/knowledge_base.py`; `docs/MODELO.md`. | Validar con un estudiante real y registrar evidencia (Edwin); demo guiada. |
| 2 | Integración de unidades | 20 | **Parcial** | El tutor cubre procesos, memoria, kernel, comandos y archivos. La app incluye el simulador de procesos, el laboratorio de memoria y la terminal. `docs/UNIDADES.md` deja el mapeo U1–U5 como tentativo. | Confirmar U1–U5 con el programa oficial (Edwin). |
| 3 | Calidad del modelo | 15 | **Cumple** | TF-IDF + Regresión Logística justificado; validación cruzada 5 pliegues F1 macro **0.881 ± 0.014**; holdout accuracy **0.920**; comparación de modelos, umbral y palabras por tema en `reports/`; `docs/MODELO.md`. | Ampliar datos cuando haya preguntas reales de estudiantes (Dante). |
| 4 | Preprocesamiento y datos | 10 | **Cumple** | 360 preguntas educativas balanceadas (72 por tema) + 72 ejemplos de rechazo; normalización de tildes, mayúsculas, puntuación y espacios; `reports/muestra_preprocesamiento.csv`; el tutor muestra el texto normalizado; sin duplicados. | Mostrar ese paso con el guion de `docs/DEMOSTRACION.md` (Edwin). |
| 5 | Interfaz de usuario | 15 (+5 bonus) | **Cumple en lo implementado** | App web en Streamlit (bonus): inicio, cinco temas, exploración, tutor, procesos, memoria, terminal y retos. El catálogo marca los cinco módulos como listos. El tema y el apilado en pantallas estrechas están en `app.py` y `.streamlit/config.toml`. | Recorrido guiado de la exposición (Edwin). |
| 6 | Exposición (5 min) | 10 | **Guion listo; no presentada** | `docs/DEMOSTRACION.md` recorre inicio, tutor, procesos, memoria, terminal y un reto. | Hacer la presentación. No afirmar U1–U5 ni resultados de estudiantes. |
| 7 | Calidad de código y repositorio | 5 | **Cumple** | README, `requirements.txt`, código comentado, contratos comunes, 38 pruebas automáticas, ramas por integrante y Pull Requests. | Mantener README y estado al día (Edwin). |
| 8 | Innovación y creatividad | 5 | **Parcial** | Tutor con analogías, pregunta de comprobación y rechazo amable de temas fuera de alcance; simulador de procesos, indicador de memoria y retos con puntaje. | Mostrar esa interacción en la exposición (Edwin). |

## Qué queda del encargo

- **IA y tutor (Dante):** dataset propio, preprocesamiento, modelo evaluado, umbral, pruebas y documentación.
- **Frontend (Antonio):** aplicación Streamlit con los cinco temas, el tutor y las pantallas de procesos, memoria, terminal y retos.
- **Simuladores (Marco y Nicol):** procesos, memoria, terminal y retos, con pruebas y `listo=True`.
- **Repositorio y documentación:** contratos, catálogo de módulos, ramas, Pull Requests y pruebas.

Queda fuera de este cierre la instalación en un entorno vacío, la confirmación de U1–U5, la sesión con un estudiante y la exposición en vivo. El guion y el protocolo ya están en `docs/DEMOSTRACION.md` y `docs/VALIDACION.md`.

## Verificaciones ejecutadas

```powershell
python -m src.train
python -m unittest discover -s tests -v
python -m src.cli --temas
python -m src.cli "¿Qué es un proceso?"
streamlit run app.py
```

- Entrenamiento (01/12/2026): 432 ejemplos, 345/87, F1 macro CV 0.881, holdout 0.920. Umbral recomendado 0.35.
- Pruebas: 38 pruebas, todas correctas.
- App: AppTest de Streamlit sin excepciones.

## Riesgos y límites que no se deben ocultar

- El dataset es propio y pequeño (432 ejemplos); las métricas son internas, no validación externa.
- La confianza del clasificador no está calibrada; el umbral 0.35 se eligió con las sondas de `data/sondas_fuera_de_tema.csv`.
- El mapeo U1–U5 **no está confirmado** con el programa oficial: no afirmarlo como definitivo.
- Todavía no hay validación con estudiantes ni testimonios; no inventarlos.
