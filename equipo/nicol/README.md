# Nicol — terminal educativa y retos

**Rama:** `feature/nicol-terminal-retos`
**Puntaje de rúbrica que ayuda a ganar:** Integración de unidades (20), Innovación (5), Interfaz (parte de 15), Calidad de repositorio (5).

## Estado de los módulos

`src/modules/terminal.py` y `src/modules/quizzes.py` implementan la terminal y los retos. Antonio puede conectar estas API a las páginas de Streamlit.

## Qué tienes que hacer

1. **Terminal simulada** (`src/modules/terminal.py`)
   - Árbol de archivos y directorios ficticio en memoria, con ruta actual por sesión.
   - Comandos mínimos: `pwd`, `ls`, `cd`, `mkdir`, `touch`, `clear`.
   - Explicación breve de cada comando y errores didácticos (ruta inexistente, argumentos inválidos).
   - **Nunca** ejecutar comandos reales (`subprocess`, shell, archivos del proyecto).
2. **Retos** (`src/modules/quizzes.py`)
   - Banco de preguntas de opción múltiple separado de la interfaz, cubriendo los cinco temas.
   - Seleccionar pregunta, evaluar respuesta, explicar acierto/error, puntaje y resumen de temas a reforzar.
3. **Pruebas**: agrega `tests/test_terminal.py` y `tests/test_quizzes.py`.
4. **Catálogo**: al terminar cada módulo verificado, cambia `listo=True` en `src/modules/catalog.py`.
5. **Documenta** los nombres de clases y métodos para que Antonio los conecte.

## Contrato obligatorio

Todas las operaciones devuelven `ResultadoOperacion(ok, mensaje, datos)` de `src/modules/contracts.py`, con `datos` serializable.

## Integración en Streamlit

Guarda una instancia de cada clase en `st.session_state` para conservar el progreso cuando Streamlit vuelva a ejecutar la página. Para reiniciar un módulo, reemplaza su instancia por una nueva.

### Terminal

```python
from src.modules.terminal import TerminalSimulada

terminal = TerminalSimulada()
resultado = terminal.ejecutar("mkdir practicas")
resultado = terminal.ejecutar("cd practicas")
resultado = terminal.ejecutar("touch notas.txt")
resultado = terminal.ejecutar("ls")
```

- `ejecutar(linea)` devuelve `salida`, `explicacion`, `ruta_actual` y `limpiar_pantalla` en `datos`. Si `ok` es falso, muestra `mensaje` como error.
- Cuando `limpiar_pantalla` sea verdadero, borra el historial visual. La instancia conserva el árbol y el directorio actual.
- La sesión empieza en `/home/estudiante`. Se admiten rutas absolutas y relativas, `.`, `..` y nombres con espacios entre comillas. Usa `ls [directorio]`, `cd [directorio]`, `mkdir <ruta>` y `touch <ruta>` con una ruta por comando. `pwd` y `clear` se ejecutan solos. `cd` sin argumento vuelve al inicio.

### Retos

```python
from src.modules.quizzes import SesionRetos

retos = SesionRetos()
pregunta = retos.siguiente_pregunta().datos["pregunta"]
resultado = retos.responder(pregunta["id"], 1)
resumen = retos.resumen().datos
```

- `siguiente_pregunta()` devuelve `numero`, `total` y una `pregunta` con `id`, `tema`, `enunciado` y `opciones`. Cuando `finalizado` sea verdadero, muestra el resumen devuelto.
- Al enviar la respuesta, pasa el `id` mostrado y el índice de la opción elegida, empezando en cero. Usa `ok` para detectar errores de entrada y `datos["acierto"]` para evaluar una respuesta válida. Muestra `mensaje`, `explicacion` y, si corresponde, la opción indicada por `opcion_correcta`.
- Guarda el resultado de la evaluación antes de avanzar visualmente. Cada respuesta válida consume un intento y hace que `siguiente_pregunta()` devuelva la siguiente.
- `resumen()` devuelve `respondidas`, `total`, `puntaje` (un punto por acierto), `finalizado` y `temas_a_reforzar` (temas con alguna respuesta incorrecta).
- El banco tiene dos preguntas por tema y está en `BANCO_PREGUNTAS` de `src/modules/quizzes.py`.

## Verificación antes de subir

```powershell
python -m unittest discover -s tests -v
python -m src.cli --modulos
```

## Cómo trabajar

```powershell
git switch main
git pull origin main
git switch -c feature/nicol-terminal-retos
# ... implementar ...
git add src/modules/terminal.py src/modules/quizzes.py src/modules/catalog.py tests/
git commit -m "feat(terminal-retos): terminal simulada y evaluacion"
git push -u origin feature/nicol-terminal-retos
```

Abre un Pull Request a `main`. **No hagas commits directos a `main`.**

## Prompt para tu IA

Copia el contenido de [`PROMPT.md`](PROMPT.md). Versión corta:

> Implementa `src/modules/terminal.py` y `src/modules/quizzes.py` de EduSO AI siguiendo `PROMPT.md`. Terminal ficticia sin comandos reales, retos con puntaje y retroalimentación, todo con `ResultadoOperacion`, pruebas en `tests/` y catálogo actualizado.
