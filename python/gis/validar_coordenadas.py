#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validar_coordenadas.py: revisa las coordenadas de un CSV o GeoJSON de puntos.

    python python/gis/validar_coordenadas.py archivo.csv
    python python/gis/validar_coordenadas.py archivo.csv --lat latitud --lon longitud --id codigo
    python python/gis/validar_coordenadas.py puntos.geojson --reporte problemas.csv

Marca como error: coordenadas vacias, no numericas, en cero, invertidas (lat y lon
cambiadas) o fuera de El Salvador. Avisa, sin marcar error, de puntos repetidos.
Termina con codigo 1 si hay errores. Solo usa la biblioteca estandar.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Caja que contiene a El Salvador (WGS84), con un margen pequeno.
LAT_MIN, LAT_MAX = 13.0, 14.5
LON_MIN, LON_MAX = -90.2, -87.6

NOMBRES_LAT = ["lat", "latitud", "latitude", "y"]
NOMBRES_LON = ["lon", "lng", "long", "longitud", "longitude", "x"]
NOMBRES_ID = ["id", "codigo", "cod", "codigo_ce", "codigo_centro", "nie", "nombre"]


def norm(texto: str) -> str:
    t = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in t if unicodedata.category(c) != "Mn").strip().lower()


def detectar(encabezados: list[str], candidatos: list[str]) -> str | None:
    normalizados = {norm(e): e for e in encabezados}
    for c in candidatos:
        if c in normalizados:
            return normalizados[c]
    for n, original in normalizados.items():
        if any(n.startswith(c + "_") or n.endswith("_" + c) for c in candidatos if len(c) > 1):
            return original
    return None


def a_numero(valor) -> float | None:
    if valor is None:
        return None
    texto = str(valor).strip().replace(",", ".")
    if not texto:
        return None
    try:
        return float(texto)
    except ValueError:
        return float("nan")


def revisar(lat, lon) -> str | None:
    """Devuelve el problema de un punto, o None si esta bien."""
    if lat is None or lon is None:
        return "vacia"
    if lat != lat or lon != lon:
        return "no_numerica"
    if lat == 0 or lon == 0:
        return "en_cero"
    dentro = LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX
    if dentro:
        return None
    if LAT_MIN <= lon <= LAT_MAX and LON_MIN <= lat <= LON_MAX:
        return "invertida"
    if LAT_MIN <= lat <= LAT_MAX and LON_MIN <= -lon <= LON_MAX:
        return "longitud_sin_signo"
    return "fuera_de_el_salvador"


def leer_csv(ruta: Path, col_lat, col_lon, col_id):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        muestra = f.read(4096)
        f.seek(0)
        try:
            dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t|")
        except csv.Error:
            dialecto = csv.excel
        lector = csv.DictReader(f, dialect=dialecto)
        enc = lector.fieldnames or []
        col_lat = col_lat or detectar(enc, NOMBRES_LAT)
        col_lon = col_lon or detectar(enc, NOMBRES_LON)
        col_id = col_id or detectar(enc, NOMBRES_ID)
        if col_lat not in enc or col_lon not in enc:
            sys.exit(f"ERROR: no encuentro las columnas de latitud y longitud. Columnas: {enc}. Usa --lat y --lon.")
        for n, fila in enumerate(lector, start=2):
            ident = fila.get(col_id, "") if col_id else ""
            yield n, ident, a_numero(fila.get(col_lat)), a_numero(fila.get(col_lon))


def leer_geojson(ruta: Path, col_id):
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    elementos = datos.get("features", []) if datos.get("type") == "FeatureCollection" else [datos]
    for n, e in enumerate(elementos, start=1):
        geometria = (e or {}).get("geometry") or {}
        propiedades = (e or {}).get("properties") or {}
        ident = propiedades.get(col_id, "") if col_id else next((propiedades[k] for k in propiedades if norm(k) in NOMBRES_ID), "")
        if geometria.get("type") != "Point":
            continue
        coords = geometria.get("coordinates") or [None, None]
        yield n, ident, a_numero(coords[1]), a_numero(coords[0])  # GeoJSON guarda [lon, lat]


def main() -> None:
    p = argparse.ArgumentParser(description="Valida coordenadas de puntos en El Salvador.")
    p.add_argument("archivo")
    p.add_argument("--lat")
    p.add_argument("--lon")
    p.add_argument("--id", dest="col_id")
    p.add_argument("--reporte", help="CSV donde guardar los puntos con problema")
    args = p.parse_args()

    ruta = Path(args.archivo)
    if not ruta.is_file():
        sys.exit(f"ERROR: no encuentro {ruta}")
    if ruta.suffix.lower() in (".geojson", ".json"):
        puntos = leer_geojson(ruta, args.col_id)
    else:
        puntos = leer_csv(ruta, args.lat, args.lon, args.col_id)

    total = 0
    problemas = []
    conteo = Counter()
    repetidos = defaultdict(list)
    for n, ident, lat, lon in puntos:
        total += 1
        problema = revisar(lat, lon)
        if problema:
            conteo[problema] += 1
            problemas.append((n, ident, lat, lon, problema))
        else:
            repetidos[(round(lat, 6), round(lon, 6))].append(ident or n)

    grupos_repetidos = {k: v for k, v in repetidos.items() if len(v) > 1}
    print(f"Archivo: {ruta.name}")
    print(f"Puntos revisados: {total}")
    print(f"Correctos: {total - len(problemas)}")
    etiquetas = {
        "vacia": "Sin coordenada",
        "no_numerica": "Coordenada que no es numero",
        "en_cero": "Coordenada en cero",
        "invertida": "Latitud y longitud invertidas",
        "longitud_sin_signo": "Longitud sin el signo negativo",
        "fuera_de_el_salvador": "Fuera de El Salvador",
    }
    for clave, texto in etiquetas.items():
        if conteo[clave]:
            print(f"  {texto}: {conteo[clave]}")
    if problemas:
        print("Primeros casos (fila o posicion, id, lat, lon, problema):")
        for n, ident, lat, lon, problema in problemas[:10]:
            print(f"  {n}, {ident}, {lat}, {lon}, {problema}")
    if grupos_repetidos:
        puntos_rep = sum(len(v) for v in grupos_repetidos.values())
        print(f"Aviso: {puntos_rep} puntos comparten coordenada exacta con otro ({len(grupos_repetidos)} ubicaciones). Revisar si es esperado.")

    if args.reporte and problemas:
        with open(args.reporte, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["fila", "id", "lat", "lon", "problema"])
            w.writerows(problemas)
        print(f"Reporte guardado en {args.reporte}")

    if total == 0:
        sys.exit("ERROR: el archivo no trae puntos.")
    sys.exit(1 if problemas else 0)


if __name__ == "__main__":
    main()
