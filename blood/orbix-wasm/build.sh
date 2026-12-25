#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR"

if ! command -v blood >/dev/null 2>&1 && [ -x "$HOME/.blood/bin/blood" ]; then
    PATH="$HOME/.blood/bin:$PATH"
    export PATH
fi

OUT="dist/orbix_bloodhound.wasm"
mkdir -p dist

blood build orbix_wasm --release --target wasm32-unknown-unknown --emit cdylib -o "$OUT"

RAW_BYTES=$(wc -c < "$OUT" | tr -d '[:space:]')
GZIP_BYTES=$(gzip -9 -c "$OUT" | wc -c | tr -d '[:space:]')

printf 'wasm artifact: %s\n' "$OUT"
printf '  raw size:    %s bytes\n' "$RAW_BYTES"
printf '  gzip size:   %s bytes\n' "$GZIP_BYTES"
