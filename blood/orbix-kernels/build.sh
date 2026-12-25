#!/bin/sh
set -eu

export PATH="$HOME/.blood/bin:$PATH"

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$SCRIPT_DIR"

mkdir -p build

blood build orbix_kernels --release --emit cdylib --emit-header build/orbix_kernels.h -o build/liborbix_kernels.so
blood build orbix_kernels --release --emit staticlib -o build/liborbix_kernels.a
