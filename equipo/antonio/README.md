# Antonio — frontend Streamlit

**Rama:** `feature/antonio-frontend`
**Puntaje de rúbrica que ayuda a ganar:** Interfaz de usuario (15 + 5 bonus), Integración de unidades (parte de 20).

## Estado actual

`app.py` conserva Inicio, los cinco temas, la exploración y el tutor. Procesos, memoria, terminal y retos usan `SimuladorProcesos`, `LaboratorioMemoria`, `TerminalSimulada` y `SesionRetos`. El catálogo los marca `listo=True`. Si un módulo volviera a `listo=False`, su pantalla mostraría «En desarrollo» sin inventar un resultado. El tema visual está en `.streamlit/config.toml` y las columnas se apilan en pantallas estrechas.

## Contrato

```python
from src.services.tutor import ServicioTutor
respuesta = ServicioTutor().responder(pregunta)
datos = respuesta.a_dict()
```

`respuesta.requiere_reformular` indica que no hay contenido para mostrar (baja confianza o tema `otros`). No cambies el contrato sin coordinar con Dante.

## Verificación antes de subir

```powershell
streamlit run app.py
python -m unittest discover -s tests -v
```

Recorre manualmente: Inicio → tema → pregunta del tutor → respuesta; y una pregunta fuera de tema. Reporta qué viste.

## Cómo trabajar

```powershell
git switch main
git pull origin main
git switch -c feature/antonio-frontend
# ... implementar ...
git add app.py pages/
git commit -m "feat(frontend): integra modulos y mejora navegacion"
git push -u origin feature/antonio-frontend
```

Abre un Pull Request a `main`.

## Prompt para tu IA

Copia el contenido de [`PROMPT.md`](PROMPT.md). Versión corta:

> Mejora el frontend Streamlit de EduSO AI siguiendo `PROMPT.md`: diseño, páginas por módulo y conexión con `ServicioTutor`, `catalog.py` y los módulos de Marco/Nicol. No dupliques lógica del backend ni marques módulos como listos sin estarlo.
