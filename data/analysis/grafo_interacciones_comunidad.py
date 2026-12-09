#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Análisis de grafos de interacciones académicas de ChuspaSocial.

Lee las aristas anonimizadas de la red (seguimientos, comentarios y
reacciones entre usuarios) y calcula métricas para estudiar la cohesión de la
comunidad y detectar el aislamiento:

    * Grado de entrada y de salida de cada nodo (cantidad de vecinos distintos)
      y su fuerza (suma de pesos).
    * Densidad del grafo dirigido: aristas / (nodos * (nodos - 1)).
    * Componentes conexas (se ignora la dirección de las aristas) y nodos aislados.
    * Top de nodos puente: centralidad de intermediación (algoritmo de Brandes,
      sobre el grafo sin dirección y sin pesos), normalizada entre 0 y 1, y
      marca de punto de articulación (nodo cuya eliminación desconecta el grafo).

Privacidad: trabaja solo con identificadores anonimizados. El archivo de
entrada debe tener únicamente las columnas origen_hash, destino_hash y peso.
Se rechaza cualquier otra columna.

Formato de identificador anonimizado (se valida en cada arista): un hash
hexadecimal de 16 a 64 caracteres (0-9 y a-f, sin distinguir mayúsculas), por
ejemplo un SHA-256 completo o truncado a 16 o más caracteres, que no esté
formado solo por dígitos. Cualquier otro valor (nombres, correos, usuarios,
números de documento o de teléfono, tarjetas) se rechaza: el script falla con
un error y nunca reproduce el valor rechazado, ni en los mensajes de error ni
en el informe. Los identificadores válidos se normalizan a minúsculas. Los
hashes deben generarse antes, fuera de este script (por ejemplo, con SHA-256
y una sal secreta que no se comparte).

Solo usa la librería estándar de Python 3.

Formato de entrada (CSV con encabezado, o JSON si el archivo termina en .json):

    origen_hash,destino_hash,peso
    9f2a6c41d0b7e853,3c71e0a9b45d2f68,3
    3c71e0a9b45d2f68,9f2a6c41d0b7e853,1

    [{"origen_hash": "9f2a6c41d0b7e853", "destino_hash": "3c71e0a9b45d2f68", "peso": 3}]

La columna "peso" es opcional (si falta, cada arista pesa 1). Las aristas
repetidas entre el mismo par se suman y los autobucles (origen = destino) se
ignoran. Un archivo sin aristas produce un grafo vacío.

La intermediación cuesta O(nodos * aristas), por lo que es apta para grafos
de miles de nodos, no de millones.

Ejemplos de uso:

    python grafo_interacciones_comunidad.py --demo
    python grafo_interacciones_comunidad.py --archivo aristas.csv --top 10
    python grafo_interacciones_comunidad.py --archivo aristas.json --formato json
"""

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import deque

COLUMNAS_PERMITIDAS = ("origen_hash", "destino_hash", "peso")
# Formato de identificador anonimizado: hash hexadecimal de 16 a 64 caracteres.
FORMATO_ID = re.compile(r"[0-9a-fA-F]{16,64}")
TOP_POR_DEFECTO = 5
MAX_COMPONENTES_MOSTRADOS = 10


class EntradaInvalida(ValueError):
    """Error en el archivo de entrada (formato, columnas o valores)."""


# ---------------------------------------------------------------------------
# Lectura de aristas
# ---------------------------------------------------------------------------

def es_identificador_anonimizado(texto):
    """True si el texto tiene el formato de hash hexadecimal (16 a 64) y no es solo dígitos."""
    return FORMATO_ID.fullmatch(texto) is not None and not texto.isdigit()

def validar_arista(origen, destino, peso, ubicacion):
    """Valida y normaliza una arista; devuelve (origen, destino, peso)."""
    ids = []
    for nombre, valor in (("origen_hash", origen), ("destino_hash", destino)):
        if valor is None or isinstance(valor, (dict, list, bool)):
            raise EntradaInvalida("%s: falta o es inválido %s" % (ubicacion, nombre))
        texto = str(valor).strip()
        if not texto:
            raise EntradaInvalida("%s: %s está vacío" % (ubicacion, nombre))
        if not es_identificador_anonimizado(texto):
            # No se reproduce el valor recibido: podría ser un dato personal.
            raise EntradaInvalida(
                "%s: %s no tiene el formato de identificador anonimizado "
                "(hash hexadecimal de 16 a 64 caracteres que no sea solo dígitos)"
                % (ubicacion, nombre)
            )
        ids.append(texto.lower())

    if peso is None or (isinstance(peso, str) and not peso.strip()):
        valor_peso = 1.0
    else:
        try:
            valor_peso = float(peso)
        except (TypeError, ValueError):
            raise EntradaInvalida("%s: peso no numérico" % ubicacion)
        if isinstance(peso, bool) or not math.isfinite(valor_peso) or valor_peso <= 0:
            raise EntradaInvalida("%s: el peso debe ser un número finito mayor que 0" % ubicacion)
    return ids[0], ids[1], valor_peso


def validar_columnas(columnas):
    columnas = [c.strip().lower() for c in columnas if c is not None]
    extras = [c for c in columnas if c not in COLUMNAS_PERMITIDAS]
    if extras:
        raise EntradaInvalida(
            "columnas no permitidas: %s (solo se admiten %s)" % (", ".join(extras), ", ".join(COLUMNAS_PERMITIDAS))
        )
    for requerida in ("origen_hash", "destino_hash"):
        if requerida not in columnas:
            raise EntradaInvalida("falta la columna %s" % requerida)


def leer_csv(ruta):
    aristas = []
    with open(ruta, "r", encoding="utf-8-sig", newline="") as archivo:
        lector = csv.reader(archivo)
        encabezado = next(lector, None)
        if encabezado is None:
            return aristas
        columnas = [c.strip().lower() for c in encabezado]
        validar_columnas(columnas)
        indices = {nombre: columnas.index(nombre) for nombre in columnas}
        for numero, fila in enumerate(lector, start=2):
            if not any(celda.strip() for celda in fila):
                continue
            ubicacion = "línea %d" % numero
            if len(fila) != len(columnas):
                raise EntradaInvalida("%s: se esperaban %d columnas y hay %d" % (ubicacion, len(columnas), len(fila)))
            peso = fila[indices["peso"]] if "peso" in indices else None
            aristas.append(validar_arista(fila[indices["origen_hash"]], fila[indices["destino_hash"]], peso, ubicacion))
    return aristas


def leer_json(ruta):
    with open(ruta, "r", encoding="utf-8-sig") as archivo:
        datos = json.load(archivo)
    if isinstance(datos, dict):
        datos = datos.get("aristas", [])
    if not isinstance(datos, list):
        raise EntradaInvalida('el JSON debe ser una lista de aristas (o un objeto con la clave "aristas")')
    aristas = []
    for posicion, item in enumerate(datos, start=1):
        ubicacion = "arista %d" % posicion
        if not isinstance(item, dict):
            raise EntradaInvalida("%s: debe ser un objeto JSON" % ubicacion)
        validar_columnas(list(item.keys()))
        aristas.append(validar_arista(item.get("origen_hash"), item.get("destino_hash"), item.get("peso"), ubicacion))
    return aristas


def leer_aristas(ruta):
    if ruta.lower().endswith(".json"):
        return leer_json(ruta)
    return leer_csv(ruta)


# ---------------------------------------------------------------------------
# Construcción del grafo y métricas
# ---------------------------------------------------------------------------

def construir_grafo(aristas):
    """Agrupa aristas repetidas (suma pesos) e ignora autobucles."""
    nodos = set()
    pesos = {}
    autobucles = 0
    for origen, destino, peso in aristas:
        nodos.add(origen)
        nodos.add(destino)
        if origen == destino:
            autobucles += 1
            continue
        pesos[(origen, destino)] = pesos.get((origen, destino), 0.0) + peso
    return nodos, pesos, autobucles


def grados(nodos, pesos):
    """Devuelve (entrada, salida, fuerza_entrada, fuerza_salida, vecinos)."""
    entrada = dict.fromkeys(nodos, 0)
    salida = dict.fromkeys(nodos, 0)
    fuerza_entrada = dict.fromkeys(nodos, 0.0)
    fuerza_salida = dict.fromkeys(nodos, 0.0)
    vecinos = {n: set() for n in nodos}
    for (origen, destino), peso in pesos.items():
        salida[origen] += 1
        entrada[destino] += 1
        fuerza_salida[origen] += peso
        fuerza_entrada[destino] += peso
        vecinos[origen].add(destino)
        vecinos[destino].add(origen)
    return entrada, salida, fuerza_entrada, fuerza_salida, vecinos


def densidad(n_nodos, n_aristas):
    """Densidad del grafo dirigido (0 si hay menos de 2 nodos)."""
    if n_nodos < 2:
        return 0.0
    return n_aristas / (n_nodos * (n_nodos - 1))


def componentes_conexas(vecinos):
    """Componentes conexas ignorando la dirección; de mayor a menor tamaño."""
    visitados = set()
    componentes = []
    for inicio in sorted(vecinos):
        if inicio in visitados:
            continue
        visitados.add(inicio)
        cola = deque([inicio])
        componente = []
        while cola:
            actual = cola.popleft()
            componente.append(actual)
            for vecino in vecinos[actual]:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(vecino)
        componentes.append(sorted(componente))
    componentes.sort(key=lambda c: (-len(c), c[0]))
    return componentes


def intermediacion(vecinos):
    """Centralidad de intermediación (Brandes), sin dirección ni pesos, en [0, 1]."""
    nodos = sorted(vecinos)
    cb = dict.fromkeys(nodos, 0.0)
    for fuente in nodos:
        pila = []
        predecesores = {v: [] for v in nodos}
        caminos = dict.fromkeys(nodos, 0)
        caminos[fuente] = 1
        distancia = dict.fromkeys(nodos, -1)
        distancia[fuente] = 0
        cola = deque([fuente])
        while cola:
            v = cola.popleft()
            pila.append(v)
            for w in vecinos[v]:
                if distancia[w] < 0:
                    distancia[w] = distancia[v] + 1
                    cola.append(w)
                if distancia[w] == distancia[v] + 1:
                    caminos[w] += caminos[v]
                    predecesores[w].append(v)
        delta = dict.fromkeys(nodos, 0.0)
        while pila:
            w = pila.pop()
            for v in predecesores[w]:
                delta[v] += caminos[v] / caminos[w] * (1 + delta[w])
            if w != fuente:
                cb[w] += delta[w]
    n = len(nodos)
    # En un grafo sin dirección cada par se cuenta dos veces.
    factor = 0.5
    if n > 2:
        factor /= (n - 1) * (n - 2) / 2
    return {v: valor * factor for v, valor in cb.items()}


def puntos_articulacion(vecinos):
    """Nodos cuya eliminación aumenta el número de componentes (Tarjan iterativo)."""
    descubrimiento = {}
    bajo = {}
    articulaciones = set()
    tiempo = 0
    for raiz in sorted(vecinos):
        if raiz in descubrimiento:
            continue
        descubrimiento[raiz] = bajo[raiz] = tiempo
        tiempo += 1
        hijos_raiz = 0
        pila = [(raiz, None, iter(sorted(vecinos[raiz])))]
        while pila:
            v, padre, iterador = pila[-1]
            avanzo = False
            for w in iterador:
                if w == padre:
                    continue
                if w not in descubrimiento:
                    descubrimiento[w] = bajo[w] = tiempo
                    tiempo += 1
                    if v == raiz:
                        hijos_raiz += 1
                    pila.append((w, v, iter(sorted(vecinos[w]))))
                    avanzo = True
                    break
                bajo[v] = min(bajo[v], descubrimiento[w])
            if avanzo:
                continue
            pila.pop()
            if pila:
                padre_nodo = pila[-1][0]
                bajo[padre_nodo] = min(bajo[padre_nodo], bajo[v])
                if padre_nodo != raiz and bajo[v] >= descubrimiento[padre_nodo]:
                    articulaciones.add(padre_nodo)
        if hijos_raiz > 1:
            articulaciones.add(raiz)
    return articulaciones


def analizar(aristas, top=TOP_POR_DEFECTO):
    """Calcula todas las métricas y devuelve un diccionario serializable."""
    nodos, pesos, autobucles = construir_grafo(aristas)
    entrada, salida, fuerza_entrada, fuerza_salida, vecinos = grados(nodos, pesos)
    componentes = componentes_conexas(vecinos)
    tamanos = [len(c) for c in componentes]
    peso_total = sum(pesos.values())

    def top_grado(grado, fuerza):
        orden = sorted(nodos, key=lambda n: (-grado[n], -fuerza[n], n))
        return [
            {"nodo": n, "grado": grado[n], "fuerza": round(fuerza[n], 4)}
            for n in orden[:top]
            if grado[n] > 0
        ]

    cb = intermediacion(vecinos) if nodos else {}
    articulaciones = puntos_articulacion(vecinos) if nodos else set()
    orden_puentes = sorted(nodos, key=lambda n: (-cb[n], n))
    puentes = [
        {
            "nodo": n,
            "intermediacion": round(cb[n], 4),
            "punto_articulacion": n in articulaciones,
            "vecinos": len(vecinos[n]),
        }
        for n in orden_puentes
        if cb[n] > 0
    ][:top]

    return {
        "resumen": {
            "nodos": len(nodos),
            "aristas": len(pesos),
            "autobucles_ignorados": autobucles,
            "peso_total": round(peso_total, 4),
            "densidad": round(densidad(len(nodos), len(pesos)), 4),
            "componentes": len(componentes),
            "mayor_componente": tamanos[0] if tamanos else 0,
            "nodos_aislados": sum(1 for t in tamanos if t == 1),
            "puntos_articulacion": len(articulaciones),
        },
        "tamanos_componentes": tamanos,
        "grado_entrada_top": top_grado(entrada, fuerza_entrada),
        "grado_salida_top": top_grado(salida, fuerza_salida),
        "puentes_top": puentes,
    }


# ---------------------------------------------------------------------------
# Salida
# ---------------------------------------------------------------------------

def celda(valor):
    return str(valor).replace("|", "\\|")


def a_markdown(resultado):
    r = resultado["resumen"]
    lineas = ["# Análisis del grafo de interacciones", ""]
    if r["nodos"] == 0:
        lineas.append("El grafo está vacío: no hay aristas para analizar.")
        return "\n".join(lineas)

    lineas += [
        "## Resumen",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        "| Nodos | %d |" % r["nodos"],
        "| Aristas (dirigidas, sin repetir) | %d |" % r["aristas"],
        "| Peso total | %s |" % r["peso_total"],
        "| Densidad (dirigida) | %s |" % r["densidad"],
        "| Componentes conexas | %d |" % r["componentes"],
        "| Mayor componente (nodos) | %d |" % r["mayor_componente"],
        "| Nodos aislados | %d |" % r["nodos_aislados"],
        "| Puntos de articulación | %d |" % r["puntos_articulacion"],
        "| Autobucles ignorados | %d |" % r["autobucles_ignorados"],
        "",
        "## Componentes conexas",
        "",
    ]
    tamanos = resultado["tamanos_componentes"]
    mostrados = tamanos[:MAX_COMPONENTES_MOSTRADOS]
    texto = "Tamaños (de mayor a menor): " + ", ".join(str(t) for t in mostrados)
    if len(tamanos) > len(mostrados):
        texto += ", ... (%d más)" % (len(tamanos) - len(mostrados))
    lineas += [texto, ""]
    if r["componentes"] > 1:
        lineas += ["El grafo está desconectado: hay grupos sin interacción entre sí.", ""]

    for titulo, clave in (("Top por grado de entrada", "grado_entrada_top"), ("Top por grado de salida", "grado_salida_top")):
        lineas += ["## " + titulo, ""]
        if resultado[clave]:
            lineas += ["| Nodo | Grado | Fuerza (suma de pesos) |", "|---|---|---|"]
            lineas += ["| %s | %d | %s |" % (celda(f["nodo"]), f["grado"], f["fuerza"]) for f in resultado[clave]]
        else:
            lineas.append("Sin nodos con conexiones.")
        lineas.append("")

    lineas += ["## Top nodos puente", ""]
    if resultado["puentes_top"]:
        lineas += ["| Nodo | Intermediación (0-1) | Punto de articulación | Vecinos |", "|---|---|---|---|"]
        lineas += [
            "| %s | %s | %s | %d |" % (celda(p["nodo"]), p["intermediacion"], "sí" if p["punto_articulacion"] else "no", p["vecinos"])
            for p in resultado["puentes_top"]
        ]
    else:
        lineas.append("Ningún nodo actúa como puente entre otros.")
    return "\n".join(lineas)


def hash_demo(etiqueta):
    """Hash sintético de 16 caracteres para el grafo de ejemplo (no corresponde a personas)."""
    return hashlib.sha256(("demo-" + etiqueta).encode("utf-8")).hexdigest()[:16]


def aristas_demo():
    """Grafo sintético pequeño: dos grupos unidos por un puente, un par aparte y un autobucle.

    Las etiquetas (a1, b1, puente...) solo sirven para construirlo: las aristas
    usan hashes y pasan por la misma validación que cualquier archivo.
    """
    etiquetas = [
        ("a1", "a2", 3), ("a1", "a2", 2), ("a2", "a1", 1), ("a2", "a3", 2),
        ("a3", "a4", 1), ("a4", "a1", 4), ("a1", "a3", 1),
        ("b1", "b2", 2), ("b2", "b3", 1), ("b3", "b4", 3), ("b4", "b1", 1),
        ("b2", "b4", 2),
        ("a3", "puente", 2), ("puente", "b1", 2), ("b2", "puente", 1),
        ("c1", "c2", 1),
        ("solo", "solo", 1),
    ]
    return [
        validar_arista(hash_demo(o), hash_demo(d), peso, "demo")
        for o, d, peso in etiquetas
    ]


def entero_positivo(texto):
    valor = int(texto)
    if valor < 1:
        raise argparse.ArgumentTypeError("debe ser 1 o mayor")
    return valor


def construir_parser():
    parser = argparse.ArgumentParser(
        description="Analiza un grafo anonimizado de interacciones de ChuspaSocial: grado de entrada/salida, "
                    "densidad, componentes conexas y top de nodos puente.",
        epilog="Columnas de entrada: origen_hash, destino_hash y peso (opcional). Solo se admiten IDs anonimizados.",
    )
    parser.add_argument("--demo", action="store_true", help="analiza un grafo sintético pequeño incluido")
    parser.add_argument("--archivo", help="ruta del CSV (o JSON, si termina en .json) con las aristas")
    parser.add_argument("--top", type=entero_positivo, default=TOP_POR_DEFECTO,
                        help="cantidad de nodos en cada ranking (por defecto %d)" % TOP_POR_DEFECTO)
    parser.add_argument("--formato", choices=("markdown", "json"), default="markdown", help="formato de salida")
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

    aristas = []
    if args.demo:
        aristas.extend(aristas_demo())
    if args.archivo:
        try:
            aristas.extend(leer_aristas(args.archivo))
        except (OSError, ValueError) as error:  # incluye EntradaInvalida, JSONDecodeError y UnicodeDecodeError
            print("Error al leer %s: %s" % (args.archivo, error), file=sys.stderr)
            return 1

    resultado = analizar(aristas, args.top)
    if args.formato == "json":
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        print(a_markdown(resultado))
    return 0


if __name__ == "__main__":
    sys.exit(main())