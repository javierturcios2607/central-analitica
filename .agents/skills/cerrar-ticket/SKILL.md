---
name: cerrar-ticket
description: Cierra un ticket ya aprobado por Javier. Registra en CATALOGO.yaml lo reutilizable (query, script, plantilla o dashboard), marca el ticket como cerrado y hace el commit en Git. Usar cuando Javier diga "cerrar ticket" o confirme que ya entregó.
---

# Cerrar un ticket

## 1. Confirmar la aprobación

`tickets/<ticket>/checklist_puerta.md` debe tener marcada la línea `- [x] Aprobado por Javier`. Esa casilla la marca Javier, no el agente. Si no está marcada, pará y mostrale qué puntos del checklist faltan.

## 2. Rescatar lo reutilizable

Revisá lo que se produjo en el ticket y decidí, pieza por pieza, si sirve para otro pedido:

| Pieza | Va a | Antes de moverla |
| --- | --- | --- |
| Query | `sql/` | Parametrizar fechas, cortes y tablas. Encabezado según `sql/_plantilla.sql`. |
| Script | `python/` | Quitar rutas fijas y datos de ejemplo reales. |
| Tablero o mapa | `dashboards/` | Dejar la estructura y el estilo; sin datos por persona. |
| Formato de documento o prompt | `plantillas/` | Quitar el contenido del caso; dejar la estructura. |

Luego registrá cada una:

```
python python/ca.py registrar --id <tipo-nombre-corto> --tipo <sql|python|dashboard|plantilla|documento|referencia|fuente|app> --titulo "<título>" --descripcion "<qué hace y cuándo sirve>" --ruta <ruta dentro del repo> --etiquetas <a,b,c> --ticket <T-AAAA-NNN>
```

- Si reemplaza a un activo anterior, cambiá en `CATALOGO.yaml` el `estado` del anterior a `reemplazado`.
- Si nada es reutilizable, no registres nada y decilo. Un catálogo con relleno deja de servir.

## 3. Cerrar y guardar

```
python python/ca.py cerrar <T-AAAA-NNN> --commit
```

El comando valida el catálogo, marca el ticket como cerrado y hace `git add` y `git commit`. Si se detiene porque hay un archivo de datos preparado, movelo a `datos/` o a `outputs/` del ticket y volvé a correrlo. No lo fuerces.

## 4. Informar

Decile a Javier qué quedó en el catálogo, el identificador del commit y si algo quedó pendiente. No hagas `git push`.
