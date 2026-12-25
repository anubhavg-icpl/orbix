#!/bin/sh
set -eu

PLUGIN_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if [ -n "${HOME:-}" ] && [ -d "${HOME}/.blood/bin" ]; then
    PATH="${HOME}/.blood/bin:${PATH}"
    export PATH
fi

BIN="${PLUGIN_DIR}/bin/orbix-blood"

is_newer() {
    [ -n "$(find "$1" -prune -newer "$2" 2>/dev/null)" ]
}

BUILD_ONLY=0
if [ "${1:-}" = "--build-only" ]; then
    BUILD_ONLY=1
fi

NEED_BUILD=0
if [ "$BUILD_ONLY" -eq 1 ]; then
    NEED_BUILD=1
elif [ ! -x "$BIN" ]; then
    NEED_BUILD=1
elif is_newer "${PLUGIN_DIR}/main.blood" "$BIN" || is_newer "${PLUGIN_DIR}/package.blood" "$BIN"; then
    NEED_BUILD=1
fi

if [ "$NEED_BUILD" -eq 1 ]; then
    if ! command -v blood >/dev/null 2>&1; then
        printf 'orbix-blood: blood compiler not found on PATH (checked %s/.blood/bin)\n' "${HOME:-~}" >&2
        exit 1
    fi
    (
        cd "$PLUGIN_DIR"
        mkdir -p bin
        blood build -o bin/orbix-blood --release
    )
fi

if [ "$BUILD_ONLY" -eq 1 ]; then
    exit 0
fi

exec "$BIN" "$@"
