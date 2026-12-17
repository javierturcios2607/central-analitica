---
name: triage
description: Clasifica un pedido nuevo de datos (sql, proyeccion, documento, dashboard o gis), busca en CATALOGO.yaml si ya existe algo reutilizable y abre la carpeta del ticket con su brief. Usar cuando Javier diga "triage" o "nuevo ticket", pegue un pedido de WhatsApp o correo, o pida revisar el embudo.
---

# Triage de un pedido

Objetivo: que cada pedido quede como ticket, con un brief claro y con lo reutilizable ya identificado, antes de escribir una sola línea nueva.

## 1. Conseguir el pedido

- Si Javier pegó el texto del pedido, usalo tal cual.
- Si pide revisar el embudo, necesitás el CSV del Sheet (en Google Sheets: Archivo > Descargar > CSV). Pedile la ruta y corré:

  ```
  python python/ca.py embudo --csv "<ruta del CSV>"
  ```

  Crea un ticket por cada entrada que todavía no esté en `tickets/` y salta las que ya están. Seguí desde el paso 2 con cada ticket creado.

## 2. Clasificar

Un solo tipo por ticket. Si el pedido mezcla dos, gana el entregable final.

| Tipo | Es cuando piden |
| --- | --- |
| `sql` | un dato, conteo, listado o cruce que sale de BigQuery o de un archivo |
| `proyeccion` | estimar, proyectar o inferir algo que no está medido |
| `documento` | un informe, resumen, correo o presentación para alguien |
| `dashboard` | un tablero o panel HTML para explorar cifras |
| `gis` | un mapa, rutas, coordenadas o KML |

El embudo ya trae un tipo sugerido por palabras clave. Corregilo en `brief.md` si no corresponde.

## 3. Buscar en el catálogo

```
python python/ca.py buscar "<3 a 6 palabras clave>"
```

Hacé dos búsquedas con palabras distintas: una por tema (matrícula, tallas, rutas) y otra por tipo de entregable (tablero, listado, mapa). Anotá los `id` que sirven. Si un activo dice "trae datos por persona", aplica la regla de datos personales.

## 4. Abrir el ticket

Solo si no vino del embudo:

```
python python/ca.py nuevo --titulo "<título corto>" --tipo <tipo> --solicitante "<quién>" --canal <whatsapp|correo|pasillo|reunion> --pedido "<texto del pedido>"
```

Opcionales: `--fecha-limite AAAA-MM-DD`, `--nombre <palabra para la carpeta>`. El número de ticket lo asigna el comando.

## 5. Completar `brief.md`

- **Pedido:** el texto original, sin resumir. Si trae nombres o NIE de estudiantes, guardá el original en `datos/pedido_original.txt` y dejá en el brief la versión sin ellos.
- **Entregable esperado:** qué recibe el solicitante (archivo, cifra, mapa) y en qué formato.
- **Activos reutilizables:** los `id` del catálogo que encontraste, o "ninguno" si de verdad no hay.
- **Fuentes de datos:** tablas o archivos, con su corte.
- **Supuestos** y **Preguntas abiertas.**
- **Ruta:** marcá qué pasos lleva. El handoff a Claude es para narrativa o documento ejecutivo. La auditoría en Grok es para cuando un supuesto cambia la cifra.

## 6. Presentar

Mostrale a Javier el número de ticket, el tipo, qué se reutiliza y las preguntas abiertas. Si alguna pregunta cambia el resultado, esperá su respuesta antes de trabajar. Si no, seguí con el trabajo dentro de la carpeta del ticket.

## Qué no hacer

- No empezar el análisis dentro del triage.
- No inventar solicitante ni fecha límite: si faltan, se dejan vacíos y se pregunta.
- No crear un activo nuevo si el catálogo ya tiene uno que sirve con un ajuste.
