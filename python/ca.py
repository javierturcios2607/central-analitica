#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ca.py: herramienta de linea de comandos de central-analitica.

Se corre desde la raiz del repo:

    python python/ca.py buscar "matricula por centro"
    python python/ca.py nuevo --titulo "..." --tipo sql --solicitante "..." --canal whatsapp --pedido "..."
    python python/ca.py embudo --csv "C:/ruta/Embudo.csv"
    python python/ca.py lista
    python python/ca.py registrar --id sql-ejemplo --tipo sql --titulo "..." --ruta sql/ejemplo.sql --descripcion "..." --etiquetas a,b
    python python/ca.py validar
    python python/ca.py cerrar T-2026-002 --commit

Necesita Python 3.9 o mas nuevo y PyYAML (pip install pyyaml).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("Falta PyYAML. Instalalo con:  pip install pyyaml")

# La consola de Windows no siempre usa UTF-8; asi las tildes no rompen la salida.
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO = RAIZ / "CATALOGO.yaml"
TICKETS = RAIZ / "tickets"
PLANTILLA_TICKET = RAIZ / "plantillas" / "ticket"

TIPOS_TICKET = ["sql", "proyeccion", "documento", "dashboard", "gis", "por_clasificar"]
ESTADOS_TICKET = ["nuevo", "en_curso", "en_revision", "cerrado"]
TIPOS_ACTIVO = ["sql", "python", "dashboard", "plantilla", "documento", "referencia", "fuente", "app"]
UBICACIONES = ["repo", "drive", "bigquery", "cloud_run", "por_ubicar"]
ESTADOS_ACTIVO = ["vigente", "reemplazado", "por_ubicar"]
CAMPOS_ACTIVO = ["id", "tipo", "titulo", "descripcion", "ubicacion", "ruta", "fecha", "etiquetas", "datos_personales", "estado"]

# Archivos de datos: nunca se versionan (ver .gitignore y .agents/rules/02-datos-personales.md).
EXT_DATOS = {
    ".csv", ".xlsx", ".xls", ".xlsm", ".parquet", ".zip", ".kml", ".kmz", ".geojson",
    ".shp", ".shx", ".dbf", ".gpkg", ".sqlite", ".db",
}

# Mismas reglas que embudo/Codigo.gs (funcion clasificar). Si cambias una, cambia la otra.
REGLAS_TIPO = [
    ("gis", ["mapa", "ruta", "coordenad", "kml", "geo", "ubicac", "cluster", "transporte"]),
    ("dashboard", ["tablero", "dashboard", "panel", "visualiz"]),
    ("proyeccion", ["proyecc", "proyectar", "proyecta", "estim", "pronost", "inferi", "predic", "modelo"]),
    ("documento", ["informe", "documento", "resumen", "correo", "presentac", "minuta", "redact", "ejecutiv"]),
    ("sql", ["cuanto", "cuanta", "lista", "cruce", "cruzar", "conteo", "total", "consulta", "query", "base", "excel", "dato"]),
]

PALABRAS_VACIAS = {
    "de", "la", "el", "los", "las", "del", "para", "por", "con", "en", "y", "a", "un", "una", "que",
    "al", "se", "lo", "su", "sus", "es", "o", "e", "me", "mi",
}

RE_TICKET = re.compile(r"^(T-(\d{4})-(\d{3,}))_(.+)$")


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------

def sin_tildes(texto: str) -> str:
    norm = unicodedata.normalize("NFD", str(texto))
    return "".join(c for c in norm if unicodedata.category(c) != "Mn").lower()


def palabras(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", sin_tildes(texto))


def clasificar(texto: str) -> str:
    """Tipo sugerido para un pedido. Gana la primera regla que coincide."""
    lista = palabras(texto)
    for tipo, claves in REGLAS_TIPO:
        if any(p.startswith(c) for p in lista for c in claves):
            return tipo
    return "por_clasificar"


def slug(texto: str, max_palabras: int = 4) -> str:
    utiles = [p for p in palabras(texto) if p not in PALABRAS_VACIAS]
    return "_".join(utiles[:max_palabras]) or "ticket"


def hoy() -> dt.date:
    return dt.date.today()


def error(mensaje: str) -> None:
    sys.exit("ERROR: " + mensaje)


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8-sig")


# ----------------------------------------------------------------------------
# Tickets
# ----------------------------------------------------------------------------

def carpetas_ticket() -> list[Path]:
    if not TICKETS.is_dir():
        return []
    return sorted(p for p in TICKETS.iterdir() if p.is_dir() and RE_TICKET.match(p.name))


def buscar_ticket(id_ticket: str) -> Path:
    for carpeta in carpetas_ticket():
        if RE_TICKET.match(carpeta.name).group(1) == id_ticket:
            return carpeta
    error(f"No existe el ticket {id_ticket} en tickets/.")


def siguiente_id(anio: int) -> str:
    usados = [int(RE_TICKET.match(c.name).group(3)) for c in carpetas_ticket()
              if int(RE_TICKET.match(c.name).group(2)) == anio]
    return f"T-{anio}-{(max(usados) + 1 if usados else 1):03d}"


def partir_frontmatter(texto: str) -> tuple[dict, str]:
    if not texto.startswith("---"):
        return {}, texto
    partes = texto.split("\n---", 1)
    if len(partes) != 2:
        return {}, texto
    meta = yaml.safe_load(partes[0][3:]) or {}
    cuerpo = partes[1]
    if cuerpo.startswith("\n"):
        cuerpo = cuerpo[1:]
    return meta, cuerpo


def unir_frontmatter(meta: dict, cuerpo: str) -> str:
    cabecera = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=False)
    return f"---\n{cabecera}---\n{cuerpo}"


def leer_brief(carpeta: Path) -> tuple[dict, str]:
    ruta = carpeta / "brief.md"
    if not ruta.is_file():
        return {}, ""
    return partir_frontmatter(leer(ruta))


def crear_ticket(*, titulo: str, tipo: str, solicitante: str, canal: str, pedido: str,
                 fecha_limite: str = "", entrada: str = "", nombre: str = "") -> Path:
    if tipo not in TIPOS_TICKET:
        error(f"Tipo '{tipo}' no valido. Opciones: {', '.join(TIPOS_TICKET)}")
    if fecha_limite:
        try:
            dt.date.fromisoformat(fecha_limite)
        except ValueError:
            error(f"La fecha limite '{fecha_limite}' debe ir como AAAA-MM-DD.")
    if not PLANTILLA_TICKET.is_dir():
        error("No encuentro plantillas/ticket/.")

    id_ticket = siguiente_id(hoy().year)
    carpeta = TICKETS / f"{id_ticket}_{slug(nombre or titulo)}"
    carpeta.mkdir(parents=True)
    (carpeta / "datos").mkdir()
    (carpeta / "outputs").mkdir()

    meta = {
        "id": id_ticket,
        "titulo": titulo,
        "tipo": tipo,
        "estado": "nuevo",
        "solicitante": solicitante,
        "canal": canal,
        "registrado": hoy(),
        "fecha_limite": dt.date.fromisoformat(fecha_limite) if fecha_limite else None,
        "entrada": entrada or None,
    }
    reemplazos = {"{{id}}": id_ticket, "{{titulo}}": titulo, "{{pedido}}": pedido.strip() or "(pegar aqui el pedido)"}
    for plantilla in sorted(PLANTILLA_TICKET.glob("*.md")):
        texto = leer(plantilla)
        for marca, valor in reemplazos.items():
            texto = texto.replace(marca, valor)
        if plantilla.name == "brief.md":
            texto = unir_frontmatter(meta, texto)
        escribir(carpeta / plantilla.name, texto)
    return carpeta


def cmd_nuevo(args) -> None:
    carpeta = crear_ticket(
        titulo=args.titulo, tipo=args.tipo or clasificar(args.titulo + " " + args.pedido),
        solicitante=args.solicitante, canal=args.canal, pedido=args.pedido,
        fecha_limite=args.fecha_limite, entrada=args.entrada, nombre=args.nombre,
    )
    print(f"Ticket creado: {carpeta.relative_to(RAIZ).as_posix()}")
    print("Sigue: completar brief.md (ver skill triage).")


def cmd_lista(args) -> None:
    filas = []
    for carpeta in carpetas_ticket():
        meta, _ = leer_brief(carpeta)
        if args.estado and meta.get("estado") != args.estado:
            continue
        filas.append((meta.get("id", carpeta.name), meta.get("estado", "?"), meta.get("tipo", "?"),
                      str(meta.get("fecha_limite") or "-"), meta.get("solicitante") or "-", meta.get("titulo", "")))
    if not filas:
        print("No hay tickets" + (f" en estado '{args.estado}'." if args.estado else "."))
        return
    print(f"{'ID':<12} {'ESTADO':<12} {'TIPO':<15} {'LIMITE':<11} {'SOLICITA':<16} TITULO")
    for f in filas:
        print(f"{f[0]:<12} {f[1]:<12} {f[2]:<15} {f[3]:<11} {f[4][:15]:<16} {f[5]}")


# ----------------------------------------------------------------------------
# Embudo (CSV descargado del Google Sheet)
# ----------------------------------------------------------------------------

def _columna(encabezados: list[str], *claves: str) -> int:
    for i, nombre in enumerate(encabezados):
        n = sin_tildes(nombre)
        if any(c in n for c in claves):
            return i
    return -1


def cmd_embudo(args) -> None:
    ruta = Path(args.csv)
    if not ruta.is_file():
        error(f"No encuentro el archivo {ruta}")
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = list(csv.reader(f))
    if len(filas) < 2:
        print("El embudo no tiene entradas.")
        return
    enc = filas[0]
    c_pedido = _columna(enc, "que piden")
    c_quien = _columna(enc, "quien")
    c_canal = _columna(enc, "canal")
    c_entrada = _columna(enc, "entrada")
    c_tipo = _columna(enc, "tipo sugerido")
    c_limite = _columna(enc, "fecha limite")
    if c_pedido < 0 or c_entrada < 0:
        error("El CSV no trae las columnas '¿Qué piden?' y 'Entrada'. ¿Es el Sheet del embudo?")

    ya = {str(leer_brief(c)[0].get("entrada")) for c in carpetas_ticket()}

    def celda(fila, i):
        return fila[i].strip() if 0 <= i < len(fila) else ""

    creados = 0
    for fila in filas[1:]:
        entrada = celda(fila, c_entrada)
        pedido = celda(fila, c_pedido)
        if not entrada or not pedido or entrada in ya:
            continue
        tipo = celda(fila, c_tipo)
        limite = celda(fila, c_limite)
        try:
            dt.date.fromisoformat(limite)
        except ValueError:
            limite = ""
        carpeta = crear_ticket(
            titulo=" ".join(pedido.split()[:10]).rstrip(" ,;:."), tipo=tipo if tipo in TIPOS_TICKET else clasificar(pedido),
            solicitante=celda(fila, c_quien), canal=sin_tildes(celda(fila, c_canal)), pedido=pedido,
            fecha_limite=limite, entrada=entrada,
        )
        creados += 1
        print(f"{entrada} -> {carpeta.relative_to(RAIZ).as_posix()}")
    print(f"Entradas nuevas convertidas en ticket: {creados}")


# ----------------------------------------------------------------------------
# Catalogo
# ----------------------------------------------------------------------------

def cargar_catalogo() -> dict:
    if not CATALOGO.is_file():
        error("No encuentro CATALOGO.yaml en la raiz del repo.")
    datos = yaml.safe_load(leer(CATALOGO)) or {}
    datos.setdefault("activos", [])
    return datos


def cmd_buscar(args) -> None:
    consulta = [p for p in palabras(" ".join(args.texto)) if len(p) >= 3 and p not in PALABRAS_VACIAS]
    if not consulta:
        error("Escribi al menos una palabra de 3 letras o mas.")
    resultados = []
    for a in cargar_catalogo()["activos"]:
        if a.get("estado") == "reemplazado" and not args.todo:
            continue
        if args.tipo and a.get("tipo") != args.tipo:
            continue
        fuerte = palabras(f"{a.get('id', '')} {a.get('titulo', '')}")
        etiquetas = palabras(" ".join(str(e) for e in (a.get("etiquetas") or [])))
        resto = palabras(f"{a.get('descripcion', '')} {a.get('ruta', '')} {a.get('notas', '')}")
        puntos = 0
        for q in consulta:
            if any(p.startswith(q) or q.startswith(p) and len(p) >= 4 for p in fuerte):
                puntos += 3
            elif any(p.startswith(q) for p in etiquetas):
                puntos += 2
            elif any(p.startswith(q) for p in resto):
                puntos += 1
        if puntos:
            resultados.append((puntos, a))
    if not resultados:
        print("Sin coincidencias en el catalogo. Proba con otras palabras antes de crear algo nuevo.")
        return
    resultados.sort(key=lambda r: (-r[0], r[1].get("id", "")))
    for puntos, a in resultados[: args.max]:
        print(f"[{puntos:>2}] {a.get('id')}  ({a.get('tipo')}, {a.get('estado')})")
        print(f"      {a.get('titulo')}")
        print(f"      {a.get('ubicacion')}: {a.get('ruta')}")
        if a.get("datos_personales"):
            print("      OJO: trae datos por persona.")
    if len(resultados) > args.max:
        print(f"... y {len(resultados) - args.max} mas. Usa --max para verlos.")


def revisar_activo(a: dict, vistos: set) -> list[str]:
    fallas = []
    ident = a.get("id", "(sin id)")
    for campo in CAMPOS_ACTIVO:
        if campo not in a or a[campo] in (None, ""):
            fallas.append(f"{ident}: falta '{campo}'")
    if ident in vistos:
        fallas.append(f"{ident}: id repetido")
    vistos.add(ident)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", str(ident)):
        fallas.append(f"{ident}: el id va en minusculas, numeros y guiones")
    if a.get("tipo") not in TIPOS_ACTIVO:
        fallas.append(f"{ident}: tipo '{a.get('tipo')}' no valido")
    if a.get("ubicacion") not in UBICACIONES:
        fallas.append(f"{ident}: ubicacion '{a.get('ubicacion')}' no valida")
    if a.get("estado") not in ESTADOS_ACTIVO:
        fallas.append(f"{ident}: estado '{a.get('estado')}' no valido")
    if not isinstance(a.get("etiquetas"), list):
        fallas.append(f"{ident}: 'etiquetas' debe ser una lista")
    if not isinstance(a.get("datos_personales"), bool):
        fallas.append(f"{ident}: 'datos_personales' debe ser true o false")
    if a.get("ubicacion") == "repo" and a.get("ruta"):
        ruta = RAIZ / str(a["ruta"])
        if not ruta.exists():
            fallas.append(f"{ident}: no existe {a['ruta']} en el repo")
        partes = Path(str(a["ruta"])).parts
        if "datos" in partes or "outputs" in partes or Path(str(a["ruta"])).suffix.lower() in EXT_DATOS:
            fallas.append(f"{ident}: apunta a datos o resultados de un ticket; el catalogo es para lo reutilizable")
    return fallas


def cmd_registrar(args) -> None:
    catalogo = cargar_catalogo()
    activo = {
        "id": args.id,
        "tipo": args.tipo,
        "titulo": args.titulo,
        "descripcion": args.descripcion,
        "ubicacion": args.ubicacion,
        "ruta": args.ruta.replace("\\", "/") if args.ubicacion == "repo" else args.ruta,
        "fecha": hoy(),
        "etiquetas": [e.strip() for e in args.etiquetas.split(",") if e.strip()],
        "datos_personales": args.datos_personales,
        "estado": "vigente",
    }
    if args.ticket:
        activo["ticket"] = args.ticket
    if args.notas:
        activo["notas"] = args.notas
    vistos = {a.get("id") for a in catalogo["activos"]}
    fallas = revisar_activo(activo, set(vistos))
    if fallas:
        error("No se registro:\n  " + "\n  ".join(fallas))

    original = leer(CATALOGO)
    bloque = yaml.safe_dump([activo], sort_keys=False, allow_unicode=True, width=1000, default_flow_style=False)
    bloque = "".join("  " + linea if linea.strip() else linea for linea in bloque.splitlines(keepends=True))
    nuevo = original.rstrip("\n") + "\n\n" + bloque
    nuevo = re.sub(r"(?m)^actualizado:.*$", f"actualizado: {hoy().isoformat()}", nuevo, count=1)
    escribir(CATALOGO, nuevo)
    ids = [a.get("id") for a in (yaml.safe_load(leer(CATALOGO)) or {}).get("activos", [])]
    if ids.count(args.id) != 1 or len(ids) != len(catalogo["activos"]) + 1:
        escribir(CATALOGO, original)
        error("El catalogo quedo mal formado al agregar; se dejo como estaba. 'activos:' debe ser la ultima seccion del archivo.")
    print(f"Registrado en el catalogo: {args.id}")


# ----------------------------------------------------------------------------
# Validacion y cierre
# ----------------------------------------------------------------------------

def git(*argumentos: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *argumentos], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")


def es_repo_git() -> bool:
    try:
        return git("rev-parse", "--is-inside-work-tree").returncode == 0
    except FileNotFoundError:
        return False


def es_archivo_de_datos(ruta: str) -> bool:
    p = Path(ruta)
    partes = p.parts
    en_ticket = len(partes) >= 3 and partes[0] == "tickets" and partes[2] in ("datos", "outputs")
    return en_ticket or p.suffix.lower() in EXT_DATOS


def validar() -> list[str]:
    fallas: list[str] = []
    vistos: set = set()
    for a in cargar_catalogo()["activos"]:
        fallas += revisar_activo(a, vistos)
    for carpeta in carpetas_ticket():
        meta, _ = leer_brief(carpeta)
        ident = RE_TICKET.match(carpeta.name).group(1)
        if not meta:
            fallas.append(f"{carpeta.name}: falta brief.md o su encabezado")
            continue
        if meta.get("id") != ident:
            fallas.append(f"{carpeta.name}: el id del brief ({meta.get('id')}) no coincide con la carpeta")
        if meta.get("tipo") not in TIPOS_TICKET:
            fallas.append(f"{carpeta.name}: tipo '{meta.get('tipo')}' no valido")
        if meta.get("estado") not in ESTADOS_TICKET:
            fallas.append(f"{carpeta.name}: estado '{meta.get('estado')}' no valido")
    if es_repo_git():
        seguidos = git("ls-files").stdout.splitlines()
        for ruta in seguidos:
            if es_archivo_de_datos(ruta):
                fallas.append(f"Git esta siguiendo un archivo de datos: {ruta}")
    return fallas


def cmd_validar(args) -> None:
    fallas = validar()
    if fallas:
        print("Hay cosas que corregir:")
        for f in fallas:
            print("  - " + f)
        sys.exit(1)
    print(f"Todo en orden: {len(cargar_catalogo()['activos'])} activos en el catalogo, {len(carpetas_ticket())} tickets.")


def cmd_cerrar(args) -> None:
    carpeta = buscar_ticket(args.id)
    meta, cuerpo = leer_brief(carpeta)
    if not meta:
        error(f"{carpeta.name} no tiene brief.md con encabezado.")

    puerta = carpeta / "checklist_puerta.md"
    aprobado = puerta.is_file() and re.search(r"(?mi)^\s*-\s*\[x\]\s*Aprobado por Javier", leer(puerta))
    if not aprobado:
        error(f"{args.id} no esta aprobado. Javier debe marcar '- [x] Aprobado por Javier' en {puerta.relative_to(RAIZ).as_posix()}")

    fallas = validar()
    if fallas:
        error("Antes de cerrar hay que corregir:\n  " + "\n  ".join(fallas))

    if args.commit:
        # Se revisa antes de tocar nada, para no dejar el ticket cerrado sin su commit.
        if not es_repo_git():
            error("Esta carpeta todavia no es un repo de Git. Corre 'git init' y volve a intentar.")
        pendientes = git("ls-files", "-z", "--others", "--exclude-standard").stdout.split("\0")
        pendientes += git("diff", "--cached", "--name-only", "-z").stdout.split("\0")
        malos = sorted({r for r in pendientes if r and es_archivo_de_datos(r)})
        if malos:
            error("No se cerro: hay archivos de datos que entrarian al commit:\n  " + "\n  ".join(malos)
                  + "\nMovelos a datos/ u outputs/ del ticket y volve a correr el comando.")

    if meta.get("estado") != "cerrado":
        meta["estado"] = "cerrado"
        meta["cerrado"] = hoy()
        escribir(carpeta / "brief.md", unir_frontmatter(meta, cuerpo))
    print(f"{args.id} marcado como cerrado.")

    if not args.commit:
        print("No se hizo commit (falto --commit).")
        return
    git("add", "-A")
    preparados = git("diff", "--cached", "--name-only").stdout.splitlines()
    malos = [r for r in preparados if es_archivo_de_datos(r)]
    if malos:
        git("reset")
        error("No se hizo commit: hay archivos de datos preparados:\n  " + "\n  ".join(malos))
    if not preparados:
        print("No hay cambios que guardar en Git.")
        return
    resultado = git("commit", "-m", f"{args.id}: {meta.get('titulo', '')}".strip())
    if resultado.returncode != 0:
        error("Git no pudo hacer el commit:\n" + (resultado.stderr or resultado.stdout))
    print(f"Commit hecho ({git('rev-parse', '--short', 'HEAD').stdout.strip()}): {len(preparados)} archivos.")


# ----------------------------------------------------------------------------
# Entrada
# ----------------------------------------------------------------------------

def main() -> None:
    p = argparse.ArgumentParser(prog="ca.py", description="Herramientas de central-analitica.")
    sub = p.add_subparsers(dest="comando", required=True)

    s = sub.add_parser("buscar", help="Busca activos en CATALOGO.yaml")
    s.add_argument("texto", nargs="+")
    s.add_argument("--tipo", choices=TIPOS_ACTIVO)
    s.add_argument("--max", type=int, default=8)
    s.add_argument("--todo", action="store_true", help="Incluye los reemplazados")
    s.set_defaults(func=cmd_buscar)

    s = sub.add_parser("nuevo", help="Abre un ticket")
    s.add_argument("--titulo", required=True)
    s.add_argument("--tipo", choices=TIPOS_TICKET, help="Si no se da, se sugiere por palabras clave")
    s.add_argument("--solicitante", default="")
    s.add_argument("--canal", default="")
    s.add_argument("--pedido", default="")
    s.add_argument("--fecha-limite", default="", dest="fecha_limite", help="AAAA-MM-DD")
    s.add_argument("--entrada", default="", help="Numero de entrada del embudo, por ejemplo E-0007")
    s.add_argument("--nombre", default="", help="Nombre corto para la carpeta")
    s.set_defaults(func=cmd_nuevo)

    s = sub.add_parser("embudo", help="Crea tickets desde el CSV del Sheet del embudo")
    s.add_argument("--csv", required=True)
    s.set_defaults(func=cmd_embudo)

    s = sub.add_parser("lista", help="Lista los tickets")
    s.add_argument("--estado", choices=ESTADOS_TICKET)
    s.set_defaults(func=cmd_lista)

    s = sub.add_parser("registrar", help="Agrega un activo reutilizable al catalogo")
    s.add_argument("--id", required=True)
    s.add_argument("--tipo", required=True, choices=TIPOS_ACTIVO)
    s.add_argument("--titulo", required=True)
    s.add_argument("--descripcion", required=True)
    s.add_argument("--ruta", required=True)
    s.add_argument("--ubicacion", default="repo", choices=UBICACIONES)
    s.add_argument("--etiquetas", required=True, help="Separadas por coma")
    s.add_argument("--datos-personales", action="store_true", dest="datos_personales")
    s.add_argument("--ticket", default="")
    s.add_argument("--notas", default="")
    s.set_defaults(func=cmd_registrar)

    s = sub.add_parser("validar", help="Revisa catalogo, tickets y que Git no siga datos")
    s.set_defaults(func=cmd_validar)

    s = sub.add_parser("cerrar", help="Cierra un ticket aprobado")
    s.add_argument("id")
    s.add_argument("--commit", action="store_true")
    s.set_defaults(func=cmd_cerrar)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
