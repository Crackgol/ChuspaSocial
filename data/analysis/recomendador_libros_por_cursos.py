#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prototipo de recomendador de libros por materias y tags para ChuspaSocial.

Ordena primero los anuncios del marketplace más relevantes para un estudiante.
Compara el perfil del usuario (materias y tags que sigue) con las materias y
los tags de cada anuncio mediante la similitud de Jaccard y pondera el
resultado por la recencia del anuncio. Devuelve el top-K con la explicación
del puntaje (no es una caja negra).

Cómo se calcula el puntaje (siempre entre 0 y 1):

    jaccard(A, B)   = |A interseccion B| / |A union B|   (0 si ambos están vacíos)
    similitud       = peso_materias * jaccard(materias) + (1 - peso_materias) * jaccard(tags)
    recencia        = 0.5 ** (edad_en_dias / vida_media)  (1 = recién publicado)
    puntaje         = similitud * ((1 - peso_recencia) + peso_recencia * recencia)

Solo se recomiendan anuncios con alguna coincidencia (similitud mayor que 0).
Se excluyen los anuncios vendidos o retirados (status distinto de "available"),
los ocultos por moderación (hidden) y los publicados por el propio usuario.

Solo usa la librería estándar de Python 3.

Ejemplos de uso:

    python recomendador_libros_por_cursos.py --demo
    python recomendador_libros_por_cursos.py --archivo datos.json --top-k 3
    python recomendador_libros_por_cursos.py --archivo datos.json --formato json

Formato de --archivo (JSON): un objeto con el perfil del usuario y los anuncios.

    {
      "usuario": {"id": 1, "materias": [101, "calculo"], "tags": ["matematica"]},
      "anuncios": [
        {"id": 10, "userid": 2, "title": "Calculo", "author": "Stewart",
         "materias": [101], "tags": ["matematica"], "status": "available",
         "hidden": 0, "timecreated": 1790000000}
      ]
    }

Las materias pueden ser ids de curso (local_chuspasocial_lstcourse.courseid) o
nombres; los tags, los nombres de las etiquetas de Moodle. Los tags del usuario
salen de local_chuspasocial_follow (itemtype = 'tag'). Todo se compara sin
tildes ni mayúsculas. "timecreated" es un timestamp Unix en segundos.
"""

import argparse
import json
import sys
import time
import unicodedata

SEGUNDOS_POR_DIA = 86400

VIDA_MEDIA_DIAS_POR_DEFECTO = 30.0
PESO_MATERIAS_POR_DEFECTO = 0.6
PESO_RECENCIA_POR_DEFECTO = 0.3
TOP_K_POR_DEFECTO = 5


def normalizar(valor):
    """Pasa a texto, minúsculas y sin tildes para comparar de forma uniforme."""
    texto = unicodedata.normalize("NFKD", str(valor).strip().casefold())
    return "".join(c for c in texto if not unicodedata.combining(c))


def conjunto(valor):
    """Convierte una lista (o un valor suelto) en un conjunto normalizado."""
    if valor is None:
        return frozenset()
    if isinstance(valor, (list, tuple, set, frozenset)):
        elementos = valor
    else:
        elementos = [valor]
    return frozenset(n for n in (normalizar(e) for e in elementos) if n)


def jaccard(a, b):
    """Similitud de Jaccard entre dos conjuntos (0 si ambos están vacíos)."""
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def recencia(timecreated, ahora, vida_media_dias):
    """Factor entre 0 y 1: 1 si es de ahora, 0.5 tras una vida media."""
    try:
        creado = float(timecreated)
    except (TypeError, ValueError):
        return 0.0, None
    edad_dias = max(0.0, (ahora - creado) / SEGUNDOS_POR_DIA)
    return 0.5 ** (edad_dias / vida_media_dias), edad_dias


def motivo_exclusion(anuncio, usuario_id):
    """Devuelve el motivo por el que un anuncio no se recomienda, o None."""
    if str(anuncio.get("status", "available")) != "available":
        return "vendido o retirado"
    if str(anuncio.get("hidden", 0)) not in ("0", "False", "false", ""):
        return "oculto por moderación"
    if usuario_id is not None and str(anuncio.get("userid")) == str(usuario_id):
        return "anuncio propio"
    return None


def puntuar(anuncio, materias_usuario, tags_usuario, ahora, config):
    """Calcula el puntaje y la explicación de un anuncio."""
    materias = conjunto(anuncio.get("materias"))
    tags = conjunto(anuncio.get("tags"))
    sim_materias = jaccard(materias_usuario, materias)
    sim_tags = jaccard(tags_usuario, tags)
    similitud = config["peso_materias"] * sim_materias + (1 - config["peso_materias"]) * sim_tags
    factor, edad_dias = recencia(anuncio.get("timecreated"), ahora, config["vida_media"])
    peso_rec = config["peso_recencia"]
    puntaje = similitud * ((1 - peso_rec) + peso_rec * factor)
    puntaje = max(0.0, min(1.0, puntaje))

    en_comun_materias = sorted(materias_usuario & materias)
    en_comun_tags = sorted(tags_usuario & tags)
    partes = []
    if en_comun_materias:
        partes.append("coincide en materias (%s)" % ", ".join(en_comun_materias))
    if en_comun_tags:
        partes.append("coincide en tags (%s)" % ", ".join(en_comun_tags))
    if edad_dias is None:
        partes.append("sin fecha de publicación (recencia 0.00)")
    else:
        partes.append("publicado hace %d día(s) (recencia %.2f)" % (round(edad_dias), factor))
    motivo = "; ".join(partes) + "; similitud %.2f" % similitud

    return {
        "id": anuncio.get("id"),
        "titulo": anuncio.get("title", ""),
        "autor": anuncio.get("author", ""),
        "puntaje": round(puntaje, 4),
        "motivo": motivo,
        "detalle": {
            "similitud_materias": round(sim_materias, 4),
            "similitud_tags": round(sim_tags, 4),
            "similitud": round(similitud, 4),
            "recencia": round(factor, 4),
        },
        "_similitud": similitud,
        "_timecreated": anuncio.get("timecreated") if isinstance(anuncio.get("timecreated"), (int, float)) else 0,
    }


def recomendar(usuario, anuncios, ahora, top_k=TOP_K_POR_DEFECTO, config=None):
    """Devuelve (recomendaciones, excluidos) para un usuario."""
    config = config or {
        "vida_media": VIDA_MEDIA_DIAS_POR_DEFECTO,
        "peso_materias": PESO_MATERIAS_POR_DEFECTO,
        "peso_recencia": PESO_RECENCIA_POR_DEFECTO,
    }
    usuario = usuario if isinstance(usuario, dict) else {}
    usuario_id = usuario.get("id")
    materias_usuario = conjunto(usuario.get("materias"))
    tags_usuario = conjunto(usuario.get("tags"))

    candidatos = []
    excluidos = []
    for anuncio in anuncios:
        if not isinstance(anuncio, dict):
            continue
        motivo = motivo_exclusion(anuncio, usuario_id)
        if motivo:
            excluidos.append({"id": anuncio.get("id"), "motivo": motivo})
            continue
        resultado = puntuar(anuncio, materias_usuario, tags_usuario, ahora, config)
        if resultado["_similitud"] > 0:
            candidatos.append(resultado)

    candidatos.sort(key=lambda r: (-r["puntaje"], -r["_timecreated"], str(r["id"])))
    for r in candidatos:
        del r["_similitud"], r["_timecreated"]
    return candidatos[:top_k], excluidos, len(candidatos)


def cargar_archivo(ruta):
    """Lee el JSON de entrada y devuelve (usuario, anuncios)."""
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)
    if not isinstance(datos, dict):
        raise ValueError('el JSON debe ser un objeto con las claves "usuario" y "anuncios"')
    usuario = datos.get("usuario")
    anuncios = datos.get("anuncios", [])
    if not isinstance(usuario, dict):
        raise ValueError('falta el objeto "usuario"')
    if not isinstance(anuncios, list):
        raise ValueError('"anuncios" debe ser una lista')
    return usuario, anuncios


def datos_demo(ahora):
    """Datos sintéticos pequeños para verificar el recomendador de inmediato."""
    def hace(dias):
        return int(ahora - dias * SEGUNDOS_POR_DIA)

    usuario = {"id": 1, "materias": ["Cálculo", "Álgebra"], "tags": ["matemática", "universidad"]}
    anuncios = [
        {"id": 10, "userid": 2, "title": "Cálculo de una variable", "author": "J. Stewart",
         "materias": ["Cálculo"], "tags": ["matemática", "cálculo"], "status": "available", "hidden": 0,
         "timecreated": hace(3)},
        {"id": 11, "userid": 3, "title": "Álgebra lineal", "author": "S. Grossman",
         "materias": ["Álgebra"], "tags": ["matemática", "álgebra"], "status": "available", "hidden": 0,
         "timecreated": hace(40)},
        {"id": 12, "userid": 4, "title": "Cálculo II (edición antigua)", "author": "J. Stewart",
         "materias": ["Cálculo"], "tags": ["matemática"], "status": "available", "hidden": 0,
         "timecreated": hace(200)},
        {"id": 13, "userid": 5, "title": "Física universitaria", "author": "H. Young",
         "materias": ["Física"], "tags": ["física"], "status": "available", "hidden": 0,
         "timecreated": hace(2)},
        {"id": 14, "userid": 1, "title": "Cálculo (mi anuncio)", "author": "J. Stewart",
         "materias": ["Cálculo"], "tags": ["matemática"], "status": "available", "hidden": 0,
         "timecreated": hace(1)},
        {"id": 15, "userid": 6, "title": "Cálculo vendido", "author": "J. Stewart",
         "materias": ["Cálculo"], "tags": ["matemática"], "status": "sold", "hidden": 0,
         "timecreated": hace(5)},
        {"id": 16, "userid": 7, "title": "Álgebra oculta por moderación", "author": "S. Grossman",
         "materias": ["Álgebra"], "tags": ["matemática"], "status": "available", "hidden": 1,
         "timecreated": hace(5)},
    ]
    return usuario, anuncios


def imprimir_texto(usuario, recomendaciones, excluidos, total_candidatos):
    print("Recomendaciones para el usuario %s (top %d de %d con coincidencias; %d excluido(s))" % (
        usuario.get("id", "?"), len(recomendaciones), total_candidatos, len(excluidos)))
    if not recomendaciones:
        print("    sin anuncios recomendables")
    for posicion, r in enumerate(recomendaciones, start=1):
        titulo = r["titulo"] or "(sin título)"
        autor = " - %s" % r["autor"] if r["autor"] else ""
        print("%d. [id %s] %s%s  puntaje %.2f" % (posicion, r["id"], titulo, autor, r["puntaje"]))
        print("     Motivo: %s" % r["motivo"])
    for e in excluidos:
        print("    excluido [id %s]: %s" % (e["id"], e["motivo"]))


def positivo(texto):
    valor = float(texto)
    if valor <= 0:
        raise argparse.ArgumentTypeError("debe ser mayor que 0")
    return valor


def proporcion(texto):
    valor = float(texto)
    if not 0 <= valor <= 1:
        raise argparse.ArgumentTypeError("debe estar entre 0 y 1")
    return valor


def entero_positivo(texto):
    valor = int(texto)
    if valor < 1:
        raise argparse.ArgumentTypeError("debe ser 1 o mayor")
    return valor


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Prototipo de recomendador de libros por materias y tags (Jaccard + recencia).",
        epilog="Puntaje normalizado en [0, 1]; ver el docstring del archivo para la fórmula.",
    )
    parser.add_argument("--demo", action="store_true", help="recomienda sobre datos sintéticos incluidos")
    parser.add_argument("--archivo", help="ruta de un JSON con el perfil del usuario y los anuncios")
    parser.add_argument("--top-k", type=entero_positivo, default=TOP_K_POR_DEFECTO,
                        help="cantidad máxima de recomendaciones (por defecto %d)" % TOP_K_POR_DEFECTO)
    parser.add_argument("--vida-media", type=positivo, default=VIDA_MEDIA_DIAS_POR_DEFECTO,
                        help="días tras los cuales la recencia baja a la mitad (por defecto %d)" % VIDA_MEDIA_DIAS_POR_DEFECTO)
    parser.add_argument("--peso-materias", type=proporcion, default=PESO_MATERIAS_POR_DEFECTO,
                        help="peso de las materias frente a los tags, de 0 a 1 (por defecto %.1f)" % PESO_MATERIAS_POR_DEFECTO)
    parser.add_argument("--peso-recencia", type=proporcion, default=PESO_RECENCIA_POR_DEFECTO,
                        help="influencia de la recencia en el puntaje, de 0 a 1 (por defecto %.1f)" % PESO_RECENCIA_POR_DEFECTO)
    parser.add_argument("--ahora", type=float,
                        help="timestamp Unix de referencia (por defecto la hora actual; útil para resultados reproducibles)")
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
    if not (args.demo or args.archivo):
        parser.print_help()
        return 0

    ahora = args.ahora if args.ahora is not None else time.time()
    if args.archivo:
        try:
            usuario, anuncios = cargar_archivo(args.archivo)
        except (OSError, ValueError) as error:  # json.JSONDecodeError es un ValueError
            print("Error al leer %s: %s" % (args.archivo, error), file=sys.stderr)
            return 1
    else:
        usuario, anuncios = datos_demo(ahora)

    config = {
        "vida_media": args.vida_media,
        "peso_materias": args.peso_materias,
        "peso_recencia": args.peso_recencia,
    }
    recomendaciones, excluidos, total = recomendar(usuario, anuncios, ahora, args.top_k, config)

    if args.formato == "json":
        salida = {"usuario": usuario.get("id"), "recomendaciones": recomendaciones, "excluidos": excluidos}
        print(json.dumps(salida, ensure_ascii=False, indent=2))
    else:
        imprimir_texto(usuario, recomendaciones, excluidos, total)
    return 0


if __name__ == "__main__":
    sys.exit(main())