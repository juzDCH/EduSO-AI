# Decisiones

- Se conserva Streamlit y se añade Next.js. La lógica no se reescribió en TypeScript.
- La respuesta de la API sigue el sobre `{ok, mensaje, datos}` que ya usaban los módulos.
- El modelo elegido es el de mayor F1 macro en la validación cruzada registrada: SVM lineal con TF-IDF híbrido. La diferencia con la regresión logística es pequeña y está documentada en `docs/MODELO.md`.
- La red neuronal, la CNN y la red recurrente son experimentos aparte. No sustituyen al tutor. La red no clasifica el dominio del estudiante. La CNN clasifica fotografías de hardware y su prueba apartada queda en 0.417. La recurrente solo lee caracteres de las preguntas del corpus.
- El progreso de la sesión se guarda en SQLite. MySQL se usa solo si `EDUSO_MYSQL_HOST` apunta a un servidor que responde. No hay PostgreSQL.
- El ingreso `estudiante` es un perfil de demostración. La sesión anónima sigue siendo válida.
- El umbral 0.50 sale de la regla de cobertura, acierto y sondas. No es un porcentaje de aprendizaje del estudiante.
- La terminal interpreta una lista cerrada de comandos. No usa el shell del sistema.
- SJF y prioridad son no expulsivos. Un número de prioridad menor se atiende antes.
- Las misiones 02 a 05 viven en `src/modules/otras_misiones.py` y no reemplazan `MisionRecuperacion`.
- No se instalaron shadcn, Recharts, Zod ni Zustand: las pantallas actuales no los necesitan.
