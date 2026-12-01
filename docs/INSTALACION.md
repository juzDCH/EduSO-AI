# Instalación

Preparación del proyecto en el equipo donde se revisó, el 01/12/2026. No sustituye una instalación en un Python 3.11 o 3.12 recién creado: esa prueba limpia todavía no se hizo.

## Entorno comprobado

| Dato | Resultado |
| --- | --- |
| Intérprete | Python 3.14.7, ya instalado en el equipo |
| pandas | 3.0.5 |
| scikit-learn | 1.9.1 |
| joblib | 1.6.0 |
| streamlit | 1.67.0 |
| Modelo | `models/modelo_nlp.joblib` ya existía; no hizo falta reentrenar para probar el tutor |
| Pruebas | `python -m unittest discover -s tests -v` → 38 pruebas, 0 fallos |
| Consola | `python -m src.cli --modulos` lista los cinco módulos como listos |
| Tutor | `python -m src.cli "¿Qué es un proceso?"` responde el tema procesos con confianza 99 % |

El README recomienda Python 3.11 o 3.12. En 3.14.7 los paquetes de `requirements.txt` importan y las pruebas pasan. Eso no demuestra que un entorno vacío con 3.11 se instale igual.

## Pasos que pide el README

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.train
streamlit run app.py
```

`requirements.txt` pide `pandas>=2.0`, `scikit-learn>=1.3`, `joblib>=1.3` y `streamlit>=1.40`. Esos cuatro nombres coinciden con lo que importan el entrenamiento, el tutor y `app.py`.

Para probar sin abrir la interfaz:

```powershell
python -m src.cli --temas
python -m src.cli --modulos
python -m src.cli "¿Qué es un proceso?"
python -m unittest discover -s tests -v
```

## Problemas encontrados en este equipo

1. **Consulta WMI de Windows.** Al importar pandas, este equipo puede quedarse esperando en `platform._wmi_query` y el proceso no avanza. La revisión de consola y pruebas se hizo después de anular esa consulta en el proceso de Python. No se cambió el código del proyecto por eso.
2. **Streamlit y FastAPI en el mismo intérprete.** Instalar Streamlit 1.67 dejó Starlette 1.10.0. FastAPI 0.115.6, que ya estaba en ese Python, pide Starlette anterior a 0.42. EduSO AI no usa FastAPI. Quien comparta este intérprete con otro proyecto debe revisar ese aviso de pip.
3. **Entorno limpio.** No se creó un `.venv` nuevo ni se reinstaló desde cero en esta revisión. `.venv/` está en `.gitignore`.

## Qué no hace falta para arrancar

Si `models/modelo_nlp.joblib` ya está en el repositorio, `streamlit run app.py` y `python -m src.cli` pueden responder sin entrenar otra vez. `python -m src.train` vuelve a generar el modelo y la carpeta `reports/`.
