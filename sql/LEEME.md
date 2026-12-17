# sql/

Queries de BigQuery reutilizables: parametrizadas y probadas. Las queries de un solo uso se quedan en la carpeta de su ticket.

- Cada archivo empieza con el encabezado de `_plantilla.sql`.
- Los cortes y las fechas van como parámetros (`DECLARE`), no escritos dentro de la query.
- "Probada el" lleva la fecha y el total de control que dio, para poder comprobar que sigue dando lo mismo.
- Ningún NIE, nombre ni fila real dentro del archivo.
- Al agregar una, registrala: `python python/ca.py registrar --tipo sql ...`
