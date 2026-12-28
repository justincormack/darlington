#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
E=../../35-verified-low-level-evolution/library
mkdir -p build
sha256sum *.py *.sh arm.S harness.c "$E"/{A/caller/alias.rs,B/caller/alias.S,bench/api.h,bench/adapter.c,Library.lean,check.py}
for isa in amd64 arm64; do
    cc=gcc target=x86_64-unknown-linux-gnu asm="$E/B/caller/alias.S"
    if [[ $isa == arm64 ]]; then
        cc=aarch64-linux-gnu-gcc target=aarch64-unknown-linux-gnu asm=arm.S
    fi
    d=build/$isa
    mkdir -p "$d"
    /usr/bin/time -f "$isa harness %e %U %S" "$cc" -std=c11 -Wall -Wextra -Werror -I"$E/bench" -O2 -c harness.c -o "$d/harness.o"
    /usr/bin/time -f "$isa adapter %e %U %S" "$cc" -O3 -c "$E/bench/adapter.c" -o "$d/adapter.o"
    /usr/bin/time -f "$isa Rust %e %U %S" rustc --crate-name worker --edition=2021 --crate-type lib --emit=obj -O -Cpanic=abort --target "$target" "$E/A/caller/alias.rs" -o "$d/rust.o"
    /usr/bin/time -f "$isa assembly %e %U %S" "$cc" -c "$asm" -o "$d/asm.o"
    for arm in rust asm; do
        /usr/bin/time -f "$isa $arm link %e %U %S" "$cc" -no-pie "$d/harness.o" "$d/adapter.o" "$d/$arm.o" -o "$d/$arm"
    done
    sha256sum "$d"/{harness.o,adapter.o,rust.o,asm.o,rust,asm}
done
