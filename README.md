# central-analitica

Un solo lugar para los pedidos de datos. Entran por un embudo, se clasifican, se resuelven reutilizando lo que ya existe y quedan registrados para no repetir trabajo.

## El flujo

1. **Embudo.** Todo pedido (WhatsApp, correo, pasillo) se anota en el Google Form y cae en el Sheet con un número de entrada. Ver `embudo/LEEME.md`.
2. **Triage.** En Antigravity, `/triage`. Clasifica el pedido, busca en `CATALOGO.yaml` si ya hay algo parecido y abre `tickets/T-AAAA-NNN_nombre/` con su brief.
3. **Trabajo.** Antigravity resuelve dentro de la carpeta del ticket. Si hace falta narrativa o un documento ejecutivo, llena `handoff_claude.md` para pegarlo en el Project de Claude. Si hay supuestos que mueven la cifra, llena `auditoria_grok.md` para pegarlo en Grok.
4. **Puerta humana.** Javier revisa `checklist_puerta.md` (cifras, supuestos, bordes, tono) y marca la aprobación.
5. **Entrega y cierre.** Responde Javier. Después, `/cerrar-ticket` registra lo reutilizable en el catálogo y hace el commit.

## Qué hay en cada carpeta

| Carpeta | Contenido |
| --- | --- |
| `CATALOGO.yaml` | Índice de todo lo reutilizable: queries, scripts, tableros, plantillas, documentos y fuentes de BigQuery. |
| `tickets/` | Una carpeta por pedido: `brief.md`, `handoff_claude.md`, `auditoria_grok.md`, `checklist_puerta.md`, `datos/` y `outputs/`. |
| `sql/` | Queries de BigQuery parametrizadas y probadas. |
| `python/` | `ca.py` (la herramienta del flujo) y scripts reutilizables. `python/gis/` tiene el validador de coordenadas. |
| `dashboards/` | Plantillas HTML. |
| `plantillas/` | Formatos de brief y prompts. `plantillas/ticket/` es lo que se copia a cada ticket nuevo. |
| `embudo/` | El Apps Script del formulario y sus instrucciones. |
| `.agents/rules/` | Reglas fijas que Antigravity lee siempre. |
| `.agents/skills/` | Flujos repetibles: `triage`, `validar-gis`, `cerrar-ticket`. |

## Comandos

Desde la raíz del repo:

```
python python/ca.py buscar "matricula por centro"     busca en el catálogo
python python/ca.py nuevo --titulo "..." --pedido "..."   abre un ticket
python python/ca.py embudo --csv "ruta.csv"            crea tickets desde el Sheet
python python/ca.py lista                              tickets y su estado
python python/ca.py registrar --help                   agrega un activo al catálogo
python python/ca.py validar                            revisa catálogo, tickets y Git
python python/ca.py cerrar T-2026-001 --commit         cierra un ticket aprobado
python python/gis/validar_coordenadas.py puntos.csv    valida coordenadas
```

## Qué se guarda en Git y qué no

Git guarda código, queries, plantillas y los `.md` de cada ticket. Los datos y los resultados (`tickets/*/datos/`, `tickets/*/outputs/` y cualquier CSV, Excel, ZIP o KML) están en `.gitignore`. `ca.py cerrar` se niega a hacer commit si encuentra un archivo de datos preparado. La regla completa está en `.agents/rules/02-datos-personales.md`.

## Primera vez

1. Instalá lo necesario: Python 3.9 o más nuevo, Git y `pip install -r requirements.txt`.
2. En esta carpeta: `git init`, `git add -A`, `git commit -m "Estructura inicial"`.
3. Abrí la carpeta en Antigravity. Las reglas y los skills se cargan solos; probá con `/triage`.
4. Instalá el embudo siguiendo `embudo/LEEME.md`.
5. Creá el Project de Claude con el texto de `plantillas/instrucciones_project_claude.md`.
