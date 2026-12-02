# EduSO AI

Tutor educativo de Sistemas Operativos para estudiantes de primer semestre. Responde preguntas sobre **procesos, memoria, kernel, comandos y archivos** con una explicación sencilla, una analogía, un ejemplo y una pregunta de comprobación.

> **Estado:** la interfaz web está en Next.js (`apps/web`) y habla con la API Python (`apps/api`). Streamlit sigue disponible en `app.py`. Faltan un entorno vacío, el programa oficial U1–U5, una sesión con un estudiante y la exposición.

## Estado por módulo

| Módulo | Responsable | Estado |
| --- | --- | --- |
| Tutor IA: dataset, modelo, servicio y contenido | Dante | **Listo** (con mejoras opcionales) |
| Frontend Streamlit: inicio, temas, tutor y laboratorios | Antonio | **Integrado** (se conserva) |
| Interfaz Next.js y API FastAPI | Equipo | **Listo** para las pantallas que ya existían |
| Simulador de procesos y memoria | Marco | **Listo** e integrado en la interfaz |
| Terminal educativa y retos | Nicol | **Listo** e integrado en la interfaz |
| Integración, documentación, validación y demo | Edwin | **Guías listas**; faltan entorno vacío, U1–U5, sesión con estudiante y exposición |

La revisión criterio por criterio de la rúbrica está en [`docs/RUBRICA.md`](docs/RUBRICA.md). La ficha del modelo está en [`docs/MODELO.md`](docs/MODELO.md).

## Qué funciona ahora

- **Tutor:** clasifica la intención con TF-IDF de palabras y caracteres y el SVM lineal elegido en `reports/metricas.json`; entrega explicación, analogía, ejemplo y pregunta de comprobación desde una base editable.
- **Rechazo de temas ajenos:** una sexta clase `otros` y un umbral de confianza evitan responder preguntas que no son de Sistemas Operativos.
- **Frontend:** Next.js muestra inicio, once lecciones, tutor, procesos, memoria, terminal, planificación, cinco misiones, retos, logros, analítica de la sesión y las métricas reales del modelo. `app.py` sigue haciendo lo mismo en Streamlit.
- **Procesos y memoria:** transiciones con historial y una RAM ficticia de 100 MB. La interfaz solo muestra el resultado que devuelve cada simulador.
- **Terminal y retos:** la terminal virtual acepta help, pwd, ls, cd, mkdir, touch, cat, echo, cp, mv, rm, whoami, ps, top, free, df, kill, history y clear. Los retos siguen siendo diez preguntas.
- **Consola:** se puede probar el servicio sin abrir la interfaz.
- **Pruebas:** 69 pruebas automáticas de datos, preprocesamiento, servicio, entrenamiento, procesos, memoria, terminal, retos, misiones, planificación, redes, persistencia y API.

El modelo **clasifica**; no genera texto. El contenido educativo se sirve desde `src/knowledge_base.py` y se puede revisar sin reentrenar.

## Preparar y ejecutar

Se recomienda Python 3.11 o 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.train
python -m src.red_neuronal
python -m src.descargar_hardware
python -m src.cnn_hardware
python -m src.rnn_intenciones
python -m uvicorn apps.api.main:app --host 127.0.0.1 --port 8000
```

En otra terminal, la interfaz:

```powershell
cd apps/web
npm install
npm run dev
```

Abre http://127.0.0.1:3000. La API queda en http://127.0.0.1:8000 y su documentación en http://127.0.0.1:8000/docs.

Sin Docker también funciona. Con Docker: `docker compose up --build` levanta la API y la web usando SQLite. MySQL solo entra con `docker compose --profile mysql up` y `EDUSO_MYSQL_HOST=mysql`. No hay PostgreSQL.

El ingreso de demostración es `estudiante` / `eduso-demo`. La sesión anónima sigue sirviendo.

Streamlit sigue funcionando con `streamlit run app.py`. En este equipo, Streamlit 1.67 trae Starlette 1.10; por eso FastAPI tiene que ser 0.133 o posterior.

Para probar el backend por separado:

```powershell
python -m src.cli --temas
python -m src.cli "¿Qué es un proceso?"
python -m unittest discover -s tests -v
```

## Estructura

```text
EduSO-AI/
├── app.py                      # frontend Streamlit, se conserva
├── apps/
│   ├── api/main.py             # API FastAPI sobre src
│   └── web/                    # interfaz Next.js
├── pages/                      # nota de por qué no hay páginas Streamlit aquí
├── data/
│   ├── dataset.csv             # 360 preguntas educativas (72 por tema)
│   ├── ejemplos_fuera_de_tema.csv
│   └── sondas_fuera_de_tema.csv
├── models/modelo_nlp.joblib
├── reports/                    # métricas, matriz, umbral, palabras por tema
├── src/
│   ├── cli.py
│   ├── navegacion.py
│   ├── knowledge_base.py
│   ├── predictor.py
│   ├── preprocess.py
│   ├── train.py
│   ├── services/tutor.py
│   └── modules/                # módulos de Marco y Nicol + contratos
├── tests/                      # pruebas automáticas
├── docs/                       # instalación, demo, validación, rúbrica, modelo y unidades
├── equipo/                     # README y prompt de cada integrante
├── PROMPTS/README.md           # entrada rápida para el equipo
├── ESTADO_PROYECTO.md
├── PROJECT_PLAN.md
├── CONTRIBUTING.md
├── requirements.txt
└── README.md
```

## Modelo y resultados

- **Datos:** 360 preguntas educativas (72 por tema) + 72 ejemplos de rechazo; 27 sondas externas para el umbral.
- **Validación:** holdout estratificado 80/20 (semilla 42) y validación cruzada de 5 pliegues.
- **Resultados:** F1 macro en validación cruzada **0.886 ± 0.023**; holdout accuracy **0.943** y F1 **0.943**. El modelo elegido es SVM lineal con TF-IDF de palabras y caracteres.
- **Umbral:** **0.50**, con cobertura 86.7 %, acierto 95.2 % entre las preguntas respondidas y 7.4 % de aceptación de sondas fuera de tema.

Son métricas internas sobre un dataset propio y pequeño; **no son validación externa**. Cada ejecución de `python -m src.train` regenera `reports/` completo.

## Contrato del tutor para el frontend

```python
from src.services.tutor import ServicioTutor

tutor = ServicioTutor()
respuesta = tutor.responder("¿Qué pasa cuando abro un programa?")
datos = respuesta.a_dict()
```

`datos` contiene `titulo`, `explicacion`, `analogia`, `ejemplo`, `pregunta_comprobacion`, `intencion`, `intencion_sugerida`, `confianza` y `requiere_reformular`. El servicio valida texto vacío o mayor a 500 caracteres y lanza `PreguntaInvalidaError`.

## Equipo y flujo de trabajo

Cada integrante tiene su README y su prompt listo para copiar:

| Integrante | Guía | Prompt |
| --- | --- | --- |
| Dante | [README](equipo/dante/README.md) | [PROMPT](equipo/dante/PROMPT.md) |
| Antonio | [README](equipo/antonio/README.md) | [PROMPT](equipo/antonio/PROMPT.md) |
| Marco | [README](equipo/marco/README.md) | [PROMPT](equipo/marco/PROMPT.md) |
| Nicol | [README](equipo/nicol/README.md) | [PROMPT](equipo/nicol/PROMPT.md) |
| Edwin | [README](equipo/edwin/README.md) | [PROMPT](equipo/edwin/PROMPT.md) |

El índice rápido es [`PROMPTS/README.md`](PROMPTS/README.md). Cada persona parte de `main`, crea su rama (`feature/<nombre>-<parte>`), hace su commit, publica y abre un Pull Request. **No se suben commits directos a `main`.**

## Requisitos académicos por confirmar

- El programa oficial U1–U5 no está en el repositorio; el mapeo de [`docs/UNIDADES.md`](docs/UNIDADES.md) es tentativo y debe confirmarse.
- Falta la validación con un estudiante de primer semestre; no hay testimonios ni resultados de aprendizaje.
- La exposición de cinco minutos usa [`docs/DEMOSTRACION.md`](docs/DEMOSTRACION.md). Todavía no se ha presentado.
