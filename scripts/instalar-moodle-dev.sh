#!/usr/bin/env bash

set -euo pipefail

DIRECTORIO_PROYECTO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIRECTORIO_SRC="${DIRECTORIO_PROYECTO}/src"
RUTA_MOODLE="$(dirname "$DIRECTORIO_PROYECTO")/moodle"
RUTA_ENLACE="${RUTA_MOODLE}/local/chuspasocial"
DESTINO_ENLACE="../../$(basename "$DIRECTORIO_PROYECTO")/src"
REPOSITORIO_MOODLE="https://github.com/moodle/moodle.git"
RAMA_MOODLE="MOODLE_405_STABLE"

# Lista obligatoria documentada en README.md (Moodle 4.5 LTS).
EXTENSIONES_OBLIGATORIAS=(
    ctype curl dom fileinfo filter gd hash iconv intl json mbstring
    openssl pcre simplexml sodium spl xml xmlreader zip zlib
)

MODO_SIMULACION=0

mostrar_ayuda() {
    cat <<EOF
Uso: $0 [--dry-run]

Prepara un entorno de desarrollo de Moodle 4.5 LTS para ChuspaSocial.

Opciones:
  -h, --help    Muestra esta ayuda.
  --dry-run     Muestra las acciones sin modificar el sistema.

El script verifica PHP 8.1-8.3, las extensiones obligatorias y Composer 2;
clona Moodle ($RAMA_MOODLE) en $RUTA_MOODLE si no existe; crea el enlace
$RUTA_ENLACE apuntando a $DIRECTORIO_SRC y ejecuta composer install.
EOF
}

error() {
    echo "ERROR: $*" >&2
}

ejecutar() {
    if [[ "$MODO_SIMULACION" -eq 1 ]]; then
        echo "[dry-run] $*"
    else
        "$@"
    fi
}

verificar_php() {
    local version

    if ! command -v php >/dev/null 2>&1; then
        error "PHP no esta instalado o no se encuentra en PATH."
        exit 1
    fi

    if ! version="$(php -r 'echo PHP_MAJOR_VERSION . "." . PHP_MINOR_VERSION;')"; then
        error "No se pudo determinar la version de PHP."
        exit 1
    fi

    case "$version" in
        8.1|8.2|8.3)
            echo "[OK] PHP ${version}"
            ;;
        *)
            error "Se requiere PHP 8.1, 8.2 u 8.3; version detectada: ${version}."
            exit 1
            ;;
    esac
}

verificar_extensiones() {
    local cargadas faltantes=() extension

    cargadas="$(php -m | tr '[:upper:]' '[:lower:]')"

    for extension in "${EXTENSIONES_OBLIGATORIAS[@]}"; do
        if ! grep -qx "$extension" <<< "$cargadas"; then
            faltantes+=("$extension")
        fi
    done

    # README.md exige ademas una extension de base de datos.
    if ! grep -qx "pgsql" <<< "$cargadas" && ! grep -qx "mysqli" <<< "$cargadas"; then
        faltantes+=("pgsql o mysqli")
    fi

    if [[ ${#faltantes[@]} -gt 0 ]]; then
        error "Faltan extensiones PHP obligatorias: ${faltantes[*]}"
        error "Revisa la lista de README.md y habilitalas en php.ini."
        exit 1
    fi

    echo "[OK] Extensiones PHP obligatorias"
}

verificar_composer() {
    local version

    if ! command -v composer >/dev/null 2>&1; then
        error "Composer no esta instalado o no se encuentra en PATH."
        exit 1
    fi

    if ! version="$(composer --version 2>/dev/null | head -n 1)"; then
        error "No se pudo ejecutar Composer."
        exit 1
    fi

    if [[ "$version" != *"Composer version 2."* ]]; then
        error "Se requiere Composer 2; version detectada: ${version:-desconocida}."
        exit 1
    fi

    echo "[OK] ${version}"
}

preparar_moodle() {
    if [[ -e "$RUTA_MOODLE" || -L "$RUTA_MOODLE" ]]; then
        if [[ ! -d "$RUTA_MOODLE" ]]; then
            error "La ruta $RUTA_MOODLE existe pero no es un directorio. No se modifica."
            exit 1
        fi

        if [[ ! -f "$RUTA_MOODLE/version.php" || ! -f "$RUTA_MOODLE/admin/cli/install.php" ]]; then
            error "La carpeta $RUTA_MOODLE existe pero no parece una instalacion de Moodle. No se modifica."
            exit 1
        fi

        echo "[OK] Moodle ya existe en $RUTA_MOODLE"
        return
    fi

    echo "Clonando Moodle ${RAMA_MOODLE} en ${RUTA_MOODLE}..."
    ejecutar git clone --branch "$RAMA_MOODLE" --depth 1 "$REPOSITORIO_MOODLE" "$RUTA_MOODLE"
}

enlazar_plugin() {
    if [[ -L "$RUTA_ENLACE" ]]; then
        if [[ "$RUTA_ENLACE" -ef "$DIRECTORIO_SRC" ]]; then
            echo "[OK] El enlace $RUTA_ENLACE ya apunta a $DIRECTORIO_SRC"
            return
        fi

        error "El enlace $RUTA_ENLACE ya existe y apunta a otro destino. No se modifica."
        exit 1
    fi

    if [[ -e "$RUTA_ENLACE" ]]; then
        error "La ruta $RUTA_ENLACE ya existe y no es un enlace simbolico. No se modifica."
        exit 1
    fi

    if [[ ! -d "$RUTA_MOODLE" && "$MODO_SIMULACION" -eq 1 ]]; then
        echo "[dry-run] mkdir -p $(dirname "$RUTA_ENLACE")"
        echo "[dry-run] ln -s $DESTINO_ENLACE $RUTA_ENLACE"
        return
    fi

    if [[ ! -d "$RUTA_MOODLE" ]]; then
        error "No existe la carpeta de Moodle: $RUTA_MOODLE"
        exit 1
    fi

    echo "Creando enlace simbolico $RUTA_ENLACE -> $DESTINO_ENLACE"
    ejecutar mkdir -p "$(dirname "$RUTA_ENLACE")"
    ejecutar ln -s "$DESTINO_ENLACE" "$RUTA_ENLACE"
}

instalar_dependencias() {
    if [[ ! -d "$RUTA_MOODLE" && "$MODO_SIMULACION" -eq 1 ]]; then
        echo "[dry-run] (cd ${RUTA_MOODLE} && composer install)"
        return
    fi

    if [[ ! -d "$RUTA_MOODLE" ]]; then
        error "No existe la carpeta de Moodle: $RUTA_MOODLE"
        exit 1
    fi

    echo "Instalando dependencias de Moodle con Composer..."
    (cd "$RUTA_MOODLE" && composer install)
}

main() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            -h|--help)
                mostrar_ayuda
                exit 0
                ;;
            --dry-run)
                MODO_SIMULACION=1
                ;;
            *)
                error "Opcion no reconocida: $1"
                mostrar_ayuda >&2
                exit 1
                ;;
        esac
        shift
    done

    verificar_php
    verificar_extensiones
    verificar_composer
    preparar_moodle
    enlazar_plugin
    instalar_dependencias

    if [[ "$MODO_SIMULACION" -eq 1 ]]; then
        echo "Simulacion completada. No se modifico el sistema."
    else
        echo "Entorno de desarrollo preparado correctamente."
    fi
}

main "$@"
