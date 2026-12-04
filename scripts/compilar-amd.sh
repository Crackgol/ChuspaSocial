#!/usr/bin/env bash

set -euo pipefail

DIRECTORIO_PROYECTO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

mostrar_ayuda() {
    cat <<EOF
Uso: $0 [ruta_moodle]

Compila y verifica los modulos AMD de ChuspaSocial.

Argumentos:
  ruta_moodle   Ruta de instalacion de Moodle.
                Por defecto: ../moodle
  -h, --help    Muestra esta ayuda.

Nota:
  Grunt requiere reconocer la ruta del componente local/chuspasocial.
  Si el enlace simbolico externo causa errores de ESLint o Rollup,
  puede utilizarse un montaje bind configurado previamente.
EOF
}

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
    mostrar_ayuda
    exit 0
fi

if [[ $# -gt 1 ]]; then
    echo "ERROR: Demasiados argumentos." >&2
    mostrar_ayuda
    exit 1
fi

RUTA_MOODLE="${1:-${DIRECTORIO_PROYECTO}/../moodle}"

if [[ ! -d "$RUTA_MOODLE" || ! -f "$RUTA_MOODLE/Gruntfile.js" ]]; then
    echo "ERROR: Ruta de Moodle no valida: $RUTA_MOODLE" >&2
    exit 1
fi

if ! command -v npx >/dev/null 2>&1; then
    echo "ERROR: npx no esta instalado." >&2
    exit 1
fi

if [[ ! "$RUTA_MOODLE/local/chuspasocial" -ef "$DIRECTORIO_PROYECTO/src" ]]; then
    echo "ERROR: Moodle no apunta al plugin de este repositorio." >&2
    exit 1
fi

DIRECTORIO_SRC="$DIRECTORIO_PROYECTO/src/amd/src"
DIRECTORIO_BUILD="$DIRECTORIO_PROYECTO/src/amd/build"

MODULOS=(comments follow reactions report wall)

for modulo in "${MODULOS[@]}"; do
    if [[ ! -f "$DIRECTORIO_SRC/$modulo.js" ]]; then
        echo "ERROR: No existe $modulo.js" >&2
        exit 1
    fi
done

echo "Compilando modulos AMD de ChuspaSocial..."

(
    cd "$RUTA_MOODLE"
    npx grunt amd --root=local/chuspasocial
)

echo "Verificando archivos minificados..."

estado=0

for archivo in "$DIRECTORIO_SRC"/*.js; do
    nombre="$(basename "$archivo" .js)"
    minificado="$DIRECTORIO_BUILD/$nombre.min.js"

    if [[ -f "$minificado" && -s "$minificado" ]]; then
        echo "[OK] $nombre.min.js"
    else
        echo "[ERROR] Archivo faltante o vacio: $nombre.min.js" >&2
        estado=1
    fi
done

if [[ "$estado" -ne 0 ]]; then
    echo "ERROR: La verificacion de modulos AMD ha fallado." >&2
    exit 1
fi

echo "Compilacion y verificacion AMD completadas correctamente."
exit 0
