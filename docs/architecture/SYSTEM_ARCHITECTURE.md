# Arquitectura

```text
apps/web  →  HTTP JSON  →  apps/api  →  src/
                                         reports/
                                         models/modelo_nlp.joblib
```

`apps/web` es Next.js. `apps/api/main.py` valida la sesión y delega en los módulos que ya usaba Streamlit: tutor, procesos, memoria, terminal, retos, misiones y planificación.

La sesión vive en memoria del proceso de la API. El identificador viaja en `X-Session-Id`. No hay base de datos.

El clasificador solo devuelve intención y puntuación. Las explicaciones salen de `src/knowledge_base.py`. Las recomendaciones de misión salen de reglas y llevan `origen: "reglas"`.

Más contexto en `docs/ARQUITECTURA.md`.
