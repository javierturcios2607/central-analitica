---
trigger: always_on
description: Formatos de salida (CSV en UTF-8 con BOM, códigos como texto) y trazabilidad de cada cifra que se entrega.
---

# Formatos y cifras

- **CSV siempre en UTF-8 con BOM** (`encoding="utf-8-sig"` en Python). Sin el BOM, Excel rompe tildes y eñes.
- **Códigos como texto.** SKU, NIE y códigos de centro se leen y se escriben como texto, para no perder ceros a la izquierda (un SKU como `04010001` no es un número).
- **Fechas en nombres de archivo** con formato `AAAA-MM-DD`.
- **Cada cifra con su fuente.** Toda cifra que se entrega dice de qué tabla o archivo sale, con qué corte o fecha, qué regla se aplicó y quién dio esa regla.
- **Totales de control.** Antes de entregar, los totales deben cuadrar con la fuente (filas, estudiantes únicos, centros). Si no cuadran, se explica la diferencia; no se entrega con la duda.
- **Para personas no técnicas.** Textos y tableros en español claro, con la explicación de cómo se llega a cada número.
