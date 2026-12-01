# Plan de trabajo por integrante

Este documento deja alcance, archivos, contrato de integración y criterios de terminado para que el equipo avance en paralelo.

**Estado al 01/12/2026:** tutor, procesos, memoria, terminal y retos ya están en la aplicación. Las secciones de abajo conservan el encargo original. El estado vivo está en `ESTADO_PROYECTO.md`.

## Dante — IA y backend del tutor

**Archivos:** `data/dataset.csv`, `src/preprocess.py`, `src/train.py`, `src/predictor.py`, `src/knowledge_base.py`, `src/services/tutor.py`.

**Base entregada:** 300 preguntas educativas balanceadas (60 por tema) + 60 ejemplos de rechazo; normalización reproducible; comparación de TF-IDF de palabras contra palabras + caracteres; Regresión Logística; validación cruzada de 5 pliegues y holdout 80/20; umbral 0.35 justificado con sondas externas; modelo, reportes, 17 pruebas automáticas y ficha en `docs/MODELO.md`.

**Pendiente para dejarlo sólido:** revisar cada etiqueta con el contenido oficial de la materia; ampliar con preguntas reales de estudiantes; revisar confusiones (kernel/archivos, memoria/procesos); confirmar las unidades U1–U5 con el programa oficial y actualizar `docs/UNIDADES.md`.

**Contrato para Antonio:** `ServicioTutor().responder(pregunta)` devuelve `RespuestaTutor`; llamar `respuesta.a_dict()` para obtener datos simples de mostrar. Errores de entrada se reportan como `PreguntaInvalidaError`. El entrenamiento se vuelve a generar con `python -m src.train`.

## Antonio — Frontend e integración

**Archivos:** `app.py`, `pages/`.

**Base entregada:** app Streamlit con Inicio, elección de cinco temas, contenido con analogía/ejemplo, paso a pregunta del tutor, presentación de confianza y estado de módulos. El servicio del tutor se cachea para no cargar el modelo en cada interacción.

**Pendiente:** mejorar identidad visual y diseño adaptable; separar páginas; añadir navegación a los simuladores y retos cuando estén listos; mostrar errores de entrada/modelo con mensajes útiles; no duplicar la lógica de Dante, Marco o Nicol dentro de Streamlit.

**Contrato compartido:** `src.modules.catalog.listar_modulos()` entrega tarjetas con `clave`, `titulo`, `responsable`, `listo`, `resumen` y `archivo`. Usa ese estado para mostrar “Disponible” o “En desarrollo”.

**Criterio de terminado:** la aplicación arranca con las instrucciones del README; se puede navegar a cada módulo; estados pendientes y errores se explican claramente; la interfaz funciona en el tamaño de pantalla de la demostración; la lógica permanece en `src/`.

## Marco — simuladores de Sistemas Operativos

**Archivos:** `src/modules/processes.py`, `src/modules/memory.py`.

**Procesos — pendiente:** crear proceso; transiciones válidas Nuevo → Listo → Ejecutando → Esperando/Terminado y Esperando → Listo; rechazar transiciones imposibles; devolver estado e historial para visualizar. Añadir explicación corta por transición.

**Memoria — pendiente:** RAM ficticia de 100 MB; asignar y liberar bloques por identificador; rechazar tamaños inválidos o solicitudes mayores al espacio libre; reportar ocupado/libre y bloques actuales. No tocar la RAM real del equipo.

**Criterio de terminado:** API sin dependencia de Streamlit, estados serializables a diccionarios, errores claros y escenarios de demostración descritos en README o exposición. Al terminar, cambiar `listo` a `True` en `src/modules/catalog.py`.

## Nicol — terminal, retos y material didáctico

**Archivos:** `src/modules/terminal.py`, `src/modules/quizzes.py`.

**Terminal — implementada:** intérprete con directorios y archivos ficticios en memoria. Admite `pwd`, `ls`, `cd`, `mkdir`, `touch` y `clear`, y devuelve salida y explicación del comando.

**Retos — implementados:** diez preguntas repartidas entre procesos, memoria, kernel, comandos y archivos, con explicación por respuesta, puntaje y temas a reforzar.

**Criterio de terminado:** entradas/salidas serializables, manejo de comando/pregunta inválidos y contenido revisado contra la materia. Al terminar cada módulo, actualizar `src/modules/catalog.py`.

**Formato de integración:** las operaciones de procesos, memoria, terminal y retos devuelven `ResultadoOperacion` (`ok`, `mensaje`, `datos`) desde `src/modules/contracts.py`.

La [guía de Nicol](equipo/nicol/README.md#integración-en-streamlit) documenta las API para conectar ambos módulos en Streamlit.

## Edwin — integración, calidad y entrega

**Archivos:** `docs/`, `README.md`, `PROJECT_PLAN.md`; coordina las revisiones sin apropiarse del código de los módulos.

**Base entregada:** estructura común, contratos de operación, estado de módulos y comandos de instalación/ejecución documentados.

**Pendiente:** verificar la instalación desde un entorno limpio; integrar y recorrer los cinco módulos cuando estén listos; revisar errores de integración y consistencia de documentación; preparar una guía de demostración de cinco minutos; coordinar una validación real con un estudiante y registrar resultados solo con autorización.

**Requisito académico:** pedir al equipo o docente el programa oficial U1–U5, mapear cada módulo a la unidad correcta y documentar la fuente. No adivinar ni afirmar correspondencias no confirmadas.

**Criterio de terminado:** README permite preparar y ejecutar el proyecto siguiendo pasos reproducibles; la guía de demo refleja la app real; incidencias y resultados de validación tienen evidencia; no se inventan métricas, pruebas, testimonios ni cobertura curricular.

**Documentos ya disponibles:** `docs/RUBRICA.md` (revisión de la rúbrica), `docs/MODELO.md` (ficha del modelo), `docs/ARQUITECTURA.md` (diagrama y contratos) y `docs/UNIDADES.md` (mapeo tentativo U1–U5). Faltan `INSTALACION.md`, `DEMOSTRACION.md` y `VALIDACION.md`.

## Criterios de la rúbrica y responsables

| Criterio | Pts | Dónde se cubre | Responsable |
| --- | --- | --- | --- |
| Enfoque didáctico | 20 | Tutor, base de conocimiento y validación | Dante + Edwin |
| Integración de unidades | 20 | Simuladores, terminal y retos | Marco + Nicol (+ Antonio) |
| Calidad del modelo | 15 | Dataset, entrenamiento y `docs/MODELO.md` | Dante |
| Preprocesamiento y datos | 10 | `src/preprocess.py`, `data/` y reportes | Dante |
| Interfaz de usuario | 15 (+5) | `app.py` y páginas | Antonio |
| Exposición | 10 | Guion de demo (se prepara al final) | Edwin |
| Código y repositorio | 5 | README, requirements, pruebas y PR | Todo el equipo |
| Innovación y creatividad | 5 | Retos, visualizaciones y gamificación | Nicol + Marco |

El detalle y la evidencia están en [`docs/RUBRICA.md`](docs/RUBRICA.md).

## Integración de equipo

1. Cada responsable completa su carpeta y deja el módulo con la interfaz acordada.
2. Al terminar, actualiza `src/modules/catalog.py` y la tabla de estado de este plan.
3. Edwin coordina la revisión de contratos y los recorridos completos; Antonio integra la navegación con los módulos disponibles.
4. Dante reentrena el clasificador después de revisar el dataset y guarda métricas reales.
5. Confirmar las unidades U1–U5 con el programa oficial.
6. Validar el prototipo con un estudiante de primer semestre con su autorización y documentar observaciones.
7. Preparar instalación, ejecución, capturas y exposición de cinco minutos.

## Prompts de trabajo

Las instrucciones de inicio para cada integrante están en `equipo/<nombre>/PROMPT.md`. El índice para el equipo es `PROMPTS/README.md`: muestra lo hecho, lo pendiente, el nombre de cada rama y los pasos para abrir un Pull Request a `main`.

## Trabajo con GitHub

El repositorio compartido es `https://github.com/juzDCH/EduSO-AI`. Cada integrante clona `main`, crea la rama que indica su prompt, publica sus cambios en esa rama y abre un Pull Request hacia `main`. Edwin coordina revisión e integración. El procedimiento completo está en `CONTRIBUTING.md`.
