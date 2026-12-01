# Demostración de cinco minutos

Guion para la exposición. Solo incluye funciones que están en la aplicación y que se recorrieron. El mapeo oficial U1–U5 no está confirmado: no afirmarlo en la presentación.

Abrir con `streamlit run app.py`. El menú está en la barra lateral.

## Minuto 0 — Inicio

Mostrar las cinco tarjetas: Procesos, Comandos Linux, Memoria RAM, Archivos y carpetas, y Kernel. En Laboratorios, los cinco módulos dicen «Listo». Decir que el tutor clasifica la pregunta y entrega un texto ya escrito; no redacta la respuesta.

## Minuto 1 — Un tema y el tutor

1. Pulsar **Explorar tema** en Procesos. Enseñar la idea, la comparación, el ejemplo y la pregunta de comprobación.
2. Pulsar **Preguntarle al tutor sobre este tema**.
3. Consultar «¿Qué es un proceso?». Abrir «Cómo prepara el modelo tu pregunta» y mostrar el texto sin tildes y en minúsculas.
4. La respuesta queda en procesos, con explicación, analogía, ejemplo y confianza.
5. Borrar la pregunta y consultar vacío: la app pide escribir algo.
6. Consultar «¿Cuál es la capital de Francia?»: queda fuera de los cinco temas y no inventa una clase de Sistemas Operativos.

## Minuto 2 — Procesos

1. Abrir **Procesos**.
2. Crear el proceso `navegador`. Nace en Nuevo.
3. Intentar Nuevo → Ejecutando. El simulador lo rechaza y el estado sigue en Nuevo.
4. Pasar a Listo. El historial explica el cambio.

## Minuto 3 — Memoria

1. Abrir **Memoria**. La barra parte de 100 MB ficticios.
2. Asignar 10 MB al proceso 1.
3. Pedir 100 MB: avisa que solo quedan 90 MB libres y no crea otro bloque.
4. Liberar el bloque. Vuelven a quedar 100 MB libres. Aclarar que no es la RAM del equipo.

## Minuto 4 — Terminal y un reto

1. Abrir **Terminal**. Ejecutar `mkdir practicas` y `ls`. Deben aparecer `bienvenida.txt`, `documentos/` y `practicas/`.
2. Ejecutar `rm practicas`. El comando no existe y no borra nada del equipo.
3. Abrir **Retos**. Responder la primera pregunta. El puntaje pasa a 1 de 1 si es correcta, y aparece la explicación y la pregunta siguiente.

## Cierre

Decir tres límites, sin adornos:

- Las métricas del modelo son internas, de `docs/MODELO.md`, no de una prueba con estudiantes.
- Todavía no hay una sesión registrada con un estudiante de primer semestre.
- El programa oficial U1–U5 no está en el repositorio; el mapeo de `docs/UNIDADES.md` es tentativo.
