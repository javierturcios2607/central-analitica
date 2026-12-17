---
trigger: always_on
description: Qué puede ir a Git, a Claude y a Grok. Ningún dato por persona sale del equipo ni de BigQuery.
---

# Datos personales: nada personal sale

Los tickets usan datos de estudiantes (nombre, NIE, fecha de nacimiento, discapacidad) y de directores. Regla fijada por Javier el 17 de diciembre de 2026:

- **Git guarda solo código, queries, plantillas y los `.md` del ticket.** Los datos van en `tickets/*/datos/` y los resultados en `tickets/*/outputs/`; las dos carpetas están en `.gitignore`. No uses `git add -f` ni cambies el `.gitignore` para meter datos.
- **Sin datos dentro del código ni de los `.md`.** Nada de NIE, nombres de estudiantes o filas reales en queries, scripts, comentarios, briefs o mensajes de commit. Si el pedido original los trae, guardá el texto completo en `datos/pedido_original.txt` y dejá en `brief.md` la versión sin ellos. Para ejemplos, datos inventados.
- **A Grok solo van supuestos y cifras agregadas.** `auditoria_grok.md` no lleva filas por persona, nombres de estudiantes ni archivos de datos.
- **A Claude van el brief y los agregados.** `handoff_claude.md` lleva contexto, cifras agregadas con su fuente y lo que hay que redactar; nunca filas por persona.
- **BigQuery es de solo lectura.** Proyecto `ciencia-datos-405918`. No se borran ni se modifican tablas existentes; lo nuevo se crea aparte y solo si Javier lo pide.
- **Sin `git push` por cuenta propia.** El repo es local hasta que Javier diga otra cosa.

Si una tarea no se puede hacer sin romper una de estas reglas, pará y preguntale a Javier.
