#!/bin/bash
set -euo pipefail
cache=${KRAKEN35:-/tmp/kraken35}
export ELAN_TOOLCHAIN=leanprover/lean4:v4.37.1
pin=83734e6c1ea9fd9afcfa489e7d4fb64cebf7ac47
mkdir -p "$cache"
cd "$cache"
time curl -fsSL "https://codeload.github.com/leanprover/doppio/tar.gz/$pin" |
    tar xz --strip-components=1 "doppio-$pin/kraken/f354d1e3" "doppio-$pin/Doppio/Bytes/Decode.lean"
time (cd kraken/f354d1e3 && lake build Kraken.X64.Semantics)
export LEAN_PATH="$PWD/kraken/f354d1e3/.lake/build/lib/lean:$PWD"
time lean -o Doppio/Bytes/Decode.olean Doppio/Bytes/Decode.lean
sha256sum Doppio/Bytes/Decode.lean kraken/f354d1e3/Kraken/X64/{Semantics,Syntax}.lean
