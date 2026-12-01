# Páginas del frontend

La aplicación sigue arrancando en `app.py`. Ahí están Inicio, Explorar temas, Tutor IA y las pantallas de cada módulo.

`src/navegacion.py` decide, a partir de `src/modules/catalog.py`, si una pantalla se habilita o se muestra como «En desarrollo». Esa lógica no vive en `pages/`: Streamlit publica cada archivo `.py` de esa carpeta como una página propia.

- Tutor, procesos, memoria, terminal y retos se conectan a `ServicioTutor`, `SimuladorProcesos`, `LaboratorioMemoria`, `TerminalSimulada` y `SesionRetos`.
- Si el catálogo deja un módulo en `listo=False`, esa pantalla vuelve a mostrarse como «En desarrollo».
