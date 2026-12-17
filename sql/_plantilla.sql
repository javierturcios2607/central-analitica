-- ============================================================================
-- Título:      (qué responde esta query, en una línea)
-- Propósito:   (para qué pedido sirve y cuándo conviene reutilizarla)
-- Tablas:      ciencia-datos-405918.<dataset>.<tabla>
-- Parámetros:  corte (DATE)
-- Devuelve:    (una fila por ...; columnas principales)
-- Datos por persona: sí / no
-- Ticket de origen: T-AAAA-NNN
-- Probada el:  AAAA-MM-DD, total de control = ...
-- ============================================================================

DECLARE corte DATE DEFAULT DATE '2026-12-09';

SELECT
  -- columnas
FROM `ciencia-datos-405918.<dataset>.<tabla>`
WHERE TRUE
  -- AND fecha <= corte
;
