---
name: validar-gis
description: Valida un resultado geográfico (CSV o GeoJSON de puntos, KML o mapa HTML con Leaflet) antes de entregarlo. Revisa coordenadas fuera de El Salvador, latitud y longitud invertidas, vacíos, repetidos y conteos contra la fuente. Usar antes de la puerta humana en todo ticket de tipo gis o que incluya un mapa.
---

# Validar un resultado geográfico

Un punto mal ubicado en un mapa se nota en la reunión, no antes. Esta revisión va siempre antes de pedirle a Javier la aprobación.

## 1. Coordenadas

```
python python/gis/validar_coordenadas.py "<archivo.csv o .geojson>"
```

- Detecta solo las columnas `lat`/`latitud` y `lon`/`lng`/`longitud`. Si se llaman distinto: `--lat <columna> --lon <columna> --id <columna>`.
- `--reporte tickets/<ticket>/outputs/coordenadas_con_problema.csv` guarda los casos.
- Si el resultado es un KML o un HTML, validá el CSV o GeoJSON del que salió.

Qué hacer con cada resultado:

| Resultado | Acción |
| --- | --- |
| Latitud y longitud invertidas | Corregir en el paso que arma el archivo, no a mano en la salida. |
| Longitud sin el signo negativo | Igual: corregir en el origen. |
| En cero, vacía o no numérica | El punto no va al mapa. Listarlo aparte para Javier. |
| Fuera de El Salvador | Revisar contra la fuente. Si la fuente ya lo trae mal, reportarlo; no adivinar la ubicación. |
| Puntos repetidos | Aviso, no error. Confirmar si es esperado (por ejemplo, dos centros en el mismo local). |

Las coordenadas van en WGS84 (EPSG:4326), en grados decimales.

## 2. Conteos contra la fuente

- Puntos en el resultado = registros de la fuente menos los descartados. Anotá las tres cifras.
- Ningún identificador repetido, salvo que el pedido lo pida.

## 3. El mapa

Abrí el HTML en el navegador y comprobá:

- Carga sin errores en la consola y se ve la capa base.
- El encuadre inicial muestra todos los puntos.
- Tres puntos elegidos al azar caen donde dice la fuente y su ventana muestra el dato correcto.
- La leyenda coincide con los colores y las cifras del mapa.

## 4. Dejar constancia

Escribí en la sección "Bordes" de `checklist_puerta.md` los puntos revisados, los correctos, los descartados y por qué. Si quedó algo sin resolver, decilo ahí; no lo escondas.
