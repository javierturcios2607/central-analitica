---
id: T-2026-001
titulo: 'Piloto de transporte escolar: Cantón Chanmico'
tipo: gis
estado: nuevo
solicitante: Uriel
canal: ''
registrado: 2026-12-17
fecha_limite: null
entrada: null
---
# T-2026-001 · Piloto de transporte escolar: Cantón Chanmico

## Pedido

Resumen de lo que Javier ha contado; falta pegar aquí el mensaje original.

Uriel pidió aplicar al Cantón Chanmico el proceso del piloto de transporte escolar: agrupar las casas (clustering con Google Open Buildings) y ordenar la recogida de menos a más estudiantes, es decir, pasar primero por donde hay pocos y después por donde hay más, para que madruguen menos. El piloto está previsto para enero de 2027.

## Entregable esperado

El mapa del caso Chanmico dentro del Atlas educativo (HTML), con el mismo estilo de satélite del primer mapa.

## Activos reutilizables

- `ref-atlas-educativo`: donde va el mapa. Falta ubicar el archivo.
- `bq-escuelas-escaladas`: tabla de escuelas con la que se trabajaron las rutas.
- `app-mapas-escaladas`: tablero de escuelas, como referencia.
- `py-validar-coordenadas`: para revisar los puntos antes de entregar.

## Fuentes de datos

| Fuente | Corte o fecha | Trae datos por persona |
| --- | --- | --- |
| Google Open Buildings (casas) | por confirmar | no |
| Estudiantes por zona del cantón | por confirmar la fuente y el corte | por confirmar |
| `ciencia-datos-405918.escaladas_modernizacion.escuelas` | por confirmar | no |

## Supuestos

1. Ninguno escrito todavía. Anotar aquí los del clustering (cuántos grupos, distancia máxima) y los del orden de recogida.

## Preguntas abiertas

1. ¿Qué parte de este pedido ya está hecha o entregada? Si ya se trabajó, anotar el avance en la bitácora y cambiar el estado.
2. ¿Dónde está el archivo del Atlas educativo? Con eso se completa `ref-atlas-educativo` en el catálogo.
3. ¿De qué fuente y con qué corte salen los estudiantes de Chanmico?
4. ¿Hay fecha límite antes de enero?

## Ruta

- [x] Antigravity resuelve en esta carpeta
- [ ] Handoff a Claude (`handoff_claude.md`): narrativa o documento ejecutivo
- [ ] Auditoría en Grok (`auditoria_grok.md`): supuestos que cambian la cifra

## Bitácora

- 2026-12-17: Ticket abierto como piloto del flujo de central-analitica.
