# Inventario de la escena de arquitectura

Los modelos se sirven desde `apps/web/public/models`. La página no los pide a un CDN.

| Pieza | Archivo | Origen | Licencia | Modificación |
| --- | --- | --- | --- | --- |
| Placa madre | `placa.glb` (1 110 896 bytes) | [Grab3D, motherboard light](https://grab3d.com/models/electronics/motherboard/) | CC0 1.0. Texto en `LICENSE-cc0.txt` | Variante light oficial, renombrada |
| CPU | `cpu.glb` (458 732 bytes) | [Grab3D, cpu preview](https://grab3d.com/models/electronics/cpu/) | CC0 1.0 | Vista previa web del mismo modelo, con texturas más chicas. Muestra el encapsulado por las dos caras |
| RAM | `ram.glb` (196 728 bytes) | [Grab3D, ram-stick preview](https://grab3d.com/models/electronics/ram-stick/) | CC0 1.0 | Vista previa web |
| SSD | `ssd.glb` (281 728 bytes) | [Grab3D, ssd preview](https://grab3d.com/models/electronics/ssd/) | CC0 1.0 | Vista previa web. Incluye un SSD de 2,5 pulgadas y un M.2 |

Grab3D declara que la geometría y las texturas salieron de scripts de Blender. Esos scripts se escribieron con ayuda de un asistente de código. Ningún modelo generativo produjo la malla ni las texturas. La suma de los cuatro archivos es 2 048 084 bytes.

La misma pieza se reutiliza en Arquitectura, la misión de recuperación, Procesos, Planificación y Memoria. El color sale del estado ya calculado de cada pantalla. Si un archivo no carga, Arquitectura dibuja la caja anterior de esa pieza. La vista isométrica sigue como alternativa. `three`, `@react-three/fiber` y `@react-three/drei` siguen en MIT.

No hay medición de fotogramas por segundo en este equipo.
