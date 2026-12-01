# Unidades curriculares y cobertura

> **Aviso importante:** el programa oficial U1–U5 no está en el repositorio. El mapeo de esta página es **tentativo** y debe confirmarse con el docente o el equipo antes de presentarlo como definitivo. No se debe afirmar una correspondencia que no esté verificada.

## Estado

El tutor cubre conceptualmente cinco bloques de Sistemas Operativos: procesos, memoria, kernel, comandos y archivos. La aplicación también incluye el simulador de procesos, el laboratorio de memoria de 100 MB y la terminal ficticia. Para la rúbrica (“integra al menos 2 unidades”), procesos y memoria son los bloques con más respaldo: explicación, analogía, ejemplo, pregunta de comprobación y simulador. El nombre oficial de cada unidad sigue sin confirmar.

## Mapeo tentativo

| Unidad | Tema probable | Cómo la cubre EduSO AI | Evidencia | Estado |
| --- | --- | --- | --- | --- |
| U1 | Introducción a los sistemas operativos | Tutor: qué es el kernel, su papel como intermediario y los servicios del sistema. | `src/knowledge_base.py` (`kernel`); 72 preguntas del tema. | Parcial, por confirmar |
| U2 | Procesos y planificación | Tutor: definición, estados, PCB, cambio de contexto, planificador, hilos. Simulador: transiciones Nuevo, Listo, Ejecutando, Esperando y Terminado. | `src/knowledge_base.py` (`procesos`); 72 preguntas; `src/modules/processes.py`. | Cubierto en la app; unidad por confirmar |
| U3 | Gestión de memoria | Tutor: RAM, memoria virtual, paginación, fallos de página, fragmentación. Laboratorio: asignar y liberar bloques en 100 MB ficticios. | `src/knowledge_base.py` (`memoria`); 72 preguntas; `src/modules/memory.py`. | Cubierto en la app; unidad por confirmar |
| U4 | Archivos y almacenamiento | Tutor: archivos, directorios, rutas, sistemas de archivos, permisos. | `src/knowledge_base.py` (`archivos`); 72 preguntas. | Parcial, por confirmar |
| U5 | Comandos y terminal (o NLP, según el programa) | Tutor: comandos básicos. Terminal ficticia: `pwd`, `ls`, `cd`, `mkdir`, `touch` y `clear`. | `src/knowledge_base.py` (`comandos`); 72 preguntas; `src/modules/terminal.py`. | Cubierto en la app; unidad por confirmar |

## Qué falta para cerrar este criterio

1. Obtener el programa oficial y confirmar el nombre exacto de cada unidad.
2. Documentar en `docs/UNIDADES.md` la fuente del programa y retirar el aviso de “tentativo”.

Mientras no exista esa confirmación, la exposición debe decir: “cubrimos procesos, memoria, kernel, comandos y archivos con el tutor, y procesos, memoria y la terminal con simuladores; el mapeo exacto a U1–U5 está por confirmar”.
