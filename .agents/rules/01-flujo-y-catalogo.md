---
trigger: always_on
description: Flujo de tickets de central-analitica. Consultar CATALOGO.yaml antes de crear algo nuevo y no entregar sin la revisión de Javier.
---

# Flujo de trabajo y catálogo

Este repo es la central de pedidos de datos de Javier Turcios. Cada pedido es un ticket en `tickets/T-AAAA-NNN_nombre/`.

- **Catálogo primero.** Antes de escribir una query, un script, un dashboard o un documento nuevo, corré `python python/ca.py buscar "<palabras clave>"`. Si hay un activo parecido, partí de él y decile a Javier cuál reutilizaste. El catálogo existe para no rehacer trabajo ni terminar con dos versiones de la misma cifra.
- **Todo dentro del ticket.** Borradores, datos y resultados viven en la carpeta del ticket (`datos/` y `outputs/`). `sql/`, `python/`, `dashboards/` y `plantillas/` son solo para versiones reutilizables y sin datos.
- **No pisar versiones.** Un resultado nuevo es un archivo nuevo con la fecha en el nombre (`_AAAA-MM-DD`). Un entregable ya enviado no se sobrescribe.
- **Permiso antes de tocar algo oficial.** Tableros oficiales, archivos ya entregados y bases que otras personas usan no se actualizan sin que Javier lo autorice en ese momento.
- **El agente prepara, Javier entrega.** Nada sale al solicitante sin que Javier revise `checklist_puerta.md`. La respuesta la manda él.
- **Cerrar con `/cerrar-ticket`.** Así lo reutilizable queda en el catálogo y en Git.

Comandos disponibles: `python python/ca.py --help`.
