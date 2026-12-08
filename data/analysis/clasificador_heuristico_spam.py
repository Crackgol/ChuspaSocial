#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clasificador heurístico de spam para priorizar la cola de moderación.

Evalúa publicaciones o anuncios de ChuspaSocial con reglas transparentes y
devuelve un puntaje de 0 a 100, un nivel de prioridad (bajo, medio o alto) y
la lista de reglas que se activaron, para que el moderador entienda por qué
un contenido aparece primero en la cola (no es una caja negra).

Señales evaluadas y puntaje máximo de cada una (suman 100):

    enlaces        25  cantidad y densidad de enlaces externos
    mayusculas     20  proporción de letras en mayúsculas
    repeticion     20  repetición de frases o de una misma palabra
    palabras_clave 20  palabras o frases sospechosas (configurables)
    reportes       15  cantidad de reportes recibidos por el contenido

Niveles: bajo (menos de 30), medio (30 a 59) y alto (60 o más).

Solo usa la librería estándar de Python 3.

Ejemplos de uso:

    python clasificador_heuristico_spam.py --demo
    python clasificador_heuristico_spam.py --texto "GANA DINERO FACIL" --reportes 2
    python clasificador_heuristico_spam.py --archivo publicaciones.json --formato json

Formato de --archivo: un JSON con una lista de objetos (o un solo objeto) con
las claves "texto" (también se aceptan "contenido", "content" o
"description"), "id" (opcional) y "reportes" (opcional, entero).
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter

# Puntaje máximo por regla. La suma debe ser 100.
PESOS = {
    "enlaces": 25,
    "mayusculas": 20,
    "repeticion": 20,
    "palabras_clave": 20,
    "reportes": 15,
}

UMBRAL_MEDIO = 30
UMBRAL_ALTO = 60

# Palabras y frases sospechosas por defecto (se comparan sin tildes ni mayúsculas).
PALABRAS_CLAVE_POR_DEFECTO = (
    "gratis",
    "oferta",
    "promocion",
    "gana dinero",
    "dinero facil",
    "haz clic",
    "click aqui",
    "urgente",
    "sorteo",
    "premio",
    "bitcoin",
    "inversion segura",
    "sin riesgo",
    "100% garantizado",
)

CLAVES_TEXTO = ("texto", "contenido", "content", "description")

RE_ENLACE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")
RE_PALABRA = re.compile(r"\w+", re.UNICODE)


def normalizar(texto):
    """Pasa a minúsculas y quita tildes para comparar de forma uniforme."""
    descompuesto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


def regla_enlaces(texto):
    """Penaliza la cantidad de enlaces externos y su densidad en el texto."""
    n = len(RE_ENLACE.findall(texto))
    if n == 0:
        return 0, None
    sin_enlaces = RE_ENLACE.sub(" ", texto)
    palabras = len(RE_PALABRA.findall(sin_enlaces))
    densidad = n / (palabras + n)
    base = {1: 5, 2: 12}.get(n, 18)
    extra = 7 if densidad >= 0.25 else 0
    puntos = min(PESOS["enlaces"], base + extra)
    detalle = "%d enlace(s) externo(s), %d%% del contenido" % (n, round(densidad * 100))
    return puntos, detalle


def regla_mayusculas(texto):
    """Penaliza el exceso de letras mayúsculas (no evalúa textos muy cortos)."""
    letras = [c for c in texto if c.isalpha()]
    if len(letras) < 10:
        return 0, None
    proporcion = sum(1 for c in letras if c.isupper()) / len(letras)
    if proporcion < 0.4:
        return 0, None
    puntos = round(5 + 15 * min(1.0, (proporcion - 0.4) / 0.4))
    return min(PESOS["mayusculas"], puntos), "%d%% de las letras están en mayúsculas" % round(proporcion * 100)


def regla_repeticion(texto):
    """Penaliza frases repetidas o una palabra que domina el texto."""
    tokens = [normalizar(t) for t in RE_PALABRA.findall(texto)]
    if len(tokens) < 6:
        return 0, None
    trigramas = list(zip(tokens, tokens[1:], tokens[2:]))
    repetido_trigramas = 1 - len(set(trigramas)) / len(trigramas)
    largos = [t for t in tokens if len(t) >= 3]
    dominante = 0.0
    if len(largos) >= 6:
        dominante = Counter(largos).most_common(1)[0][1] / len(largos)
    proporcion = max(repetido_trigramas, dominante)
    if proporcion < 0.3:
        return 0, None
    puntos = round(5 + 15 * min(1.0, (proporcion - 0.3) / 0.5))
    return min(PESOS["repeticion"], puntos), "%d%% del texto es repetido" % round(proporcion * 100)


def regla_palabras_clave(texto, palabras_clave):
    """Penaliza cada palabra o frase sospechosa distinta encontrada."""
    normal = normalizar(texto)
    halladas = []
    for palabra in palabras_clave:
        buscada = normalizar(palabra).strip()
        if not buscada or palabra in halladas:
            continue
        patron = r"(?<!\w)" + re.escape(buscada) + r"(?!\w)"
        if re.search(patron, normal):
            halladas.append(palabra)
    if not halladas:
        return 0, None
    puntos = min(PESOS["palabras_clave"], 10 * len(halladas))
    return puntos, "palabras clave: " + ", ".join(halladas)


def regla_reportes(reportes):
    """Penaliza la frecuencia de reportes (4 puntos por reporte)."""
    n = max(0, reportes)
    if n == 0:
        return 0, None
    return min(PESOS["reportes"], 4 * n), "%d reporte(s) recibido(s)" % n


def nivel_de(puntaje):
    if puntaje >= UMBRAL_ALTO:
        return "alto"
    if puntaje >= UMBRAL_MEDIO:
        return "medio"
    return "bajo"


def evaluar(texto, reportes=0, palabras_clave=PALABRAS_CLAVE_POR_DEFECTO):
    """Evalúa un contenido y devuelve puntaje, nivel y reglas activadas."""
    texto = "" if texto is None else str(texto)
    try:
        reportes = int(reportes)
    except (TypeError, ValueError):
        reportes = 0

    # Las URL se excluyen de las reglas de mayúsculas y repetición para que no
    # diluyan ni distorsionen esas señales.
    sin_enlaces = RE_ENLACE.sub(" ", texto)

    resultados = (
        ("enlaces", regla_enlaces(texto)),
        ("mayusculas", regla_mayusculas(sin_enlaces)),
        ("repeticion", regla_repeticion(sin_enlaces)),
        ("palabras_clave", regla_palabras_clave(texto, palabras_clave)),
        ("reportes", regla_reportes(reportes)),
    )
    razones = [
        {"regla": nombre, "puntos": puntos, "detalle": detalle}
        for nombre, (puntos, detalle) in resultados
        if puntos > 0
    ]
    puntaje = max(0, min(100, sum(r["puntos"] for r in razones)))
    return {"puntaje": puntaje, "nivel": nivel_de(puntaje), "razones": razones}


def extraer_texto(item):
    for clave in CLAVES_TEXTO:
        valor = item.get(clave)
        if isinstance(valor, str):
            return valor
    return ""


def cargar_archivo(ruta):
    """Lee el JSON de entrada y devuelve una lista de (id, texto, reportes)."""
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)
    if isinstance(datos, dict):
        datos = [datos]
    if not isinstance(datos, list):
        raise ValueError("el JSON debe ser una lista de objetos o un objeto")
    items = []
    for posicion, item in enumerate(datos, start=1):
        if not isinstance(item, dict):
            raise ValueError("el elemento %d no es un objeto JSON" % posicion)
        items.append((item.get("id", posicion), extraer_texto(item), item.get("reportes", 0)))
    return items


DEMO = (
    ("normal", "Vendo Cálculo de Stewart en buen estado. Escríbeme por la mensajería de Moodle.", 0),
    ("oferta", "OFERTA!!! Libro gratis para quien visite www.ejemplo.com/promo hoy mismo", 2),
    (
        "spam",
        "GANA DINERO FACIL!!! HAZ CLIC AQUI https://a.example/x https://b.example/y "
        "https://c.example/z GANA DINERO FACIL GANA DINERO FACIL GANA DINERO FACIL",
        3,
    ),
    ("vacio", "", 0),
    ("unicode", "Álgebra lineal: ¡excelente estado! 📚 数学 Ωmega ñandú — 50 Bs", 0),
)


def imprimir_texto(resultados):
    for identificador, resultado in resultados:
        print("[%s] puntaje %d/100, nivel %s" % (identificador, resultado["puntaje"], resultado["nivel"].upper()))
        if not resultado["razones"]:
            print("    sin reglas activadas")
        for razon in resultado["razones"]:
            print("    + %d  %s: %s" % (razon["puntos"], razon["regla"], razon["detalle"]))


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Clasificador heurístico de spam para priorizar la cola de moderación de ChuspaSocial.",
        epilog="Puntaje de 0 a 100; niveles: bajo (<30), medio (30-59), alto (>=60).",
    )
    parser.add_argument("--demo", action="store_true", help="evalúa unos ejemplos incluidos y muestra el resultado")
    parser.add_argument("--texto", help="evalúa un texto indicado en la línea de comandos")
    parser.add_argument("--reportes", type=int, default=0, help="reportes del texto indicado con --texto (por defecto 0)")
    parser.add_argument("--archivo", help="ruta de un JSON con una lista de objetos (texto, id, reportes)")
    parser.add_argument(
        "--palabras-clave",
        help="lista separada por comas que reemplaza las palabras clave por defecto",
    )
    parser.add_argument("--formato", choices=("texto", "json"), default="texto", help="formato de salida")
    return parser


def main(argv=None):
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    parser = construir_parser()
    args = parser.parse_args(argv)
    if not (args.demo or args.texto is not None or args.archivo):
        parser.print_help()
        return 0

    palabras = PALABRAS_CLAVE_POR_DEFECTO
    if args.palabras_clave is not None:
        palabras = tuple(p.strip() for p in args.palabras_clave.split(",") if p.strip())

    items = []
    if args.demo:
        items.extend(DEMO)
    if args.texto is not None:
        items.append(("texto", args.texto, args.reportes))
    if args.archivo:
        try:
            items.extend(cargar_archivo(args.archivo))
        except (OSError, ValueError) as error:  # json.JSONDecodeError es un ValueError
            print("Error al leer %s: %s" % (args.archivo, error), file=sys.stderr)
            return 1

    resultados = [(i, evaluar(t, r, palabras)) for i, t, r in items]
    resultados.sort(key=lambda par: par[1]["puntaje"], reverse=True)

    if args.formato == "json":
        salida = [dict(resultado, id=identificador) for identificador, resultado in resultados]
        print(json.dumps(salida, ensure_ascii=False, indent=2))
    else:
        imprimir_texto(resultados)
    return 0


if __name__ == "__main__":
    sys.exit(main())