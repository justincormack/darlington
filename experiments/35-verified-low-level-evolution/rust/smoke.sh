#!/bin/bash
set -euo pipefail
out=$(realpath -m "${1:?supply an output directory}")
mkdir -p "$out"
cd "$(dirname "$0")"
rustc +1.99.1 --version --verbose | grep -Fx "commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67"
lean --version | grep -F 6be762c4573d467cf3159beda61a8e74cc269a36
/usr/bin/time -f 'compile %es wall %Us user %Ss system' rustc +1.99.1 --edition=2021 \
    --crate-type=lib --target=x86_64-unknown-linux-gnu -Cpanic=abort -O \
    --emit=mir,obj carry.rs --out-dir "$out"
/usr/bin/time -f 'extract %es wall %Us user %Ss system' python3 smoke.py "$out/carry.mir" > "$out/Carry.lean"
cmp "$out/Carry.lean" Carry.lean
/usr/bin/time -f 'check %es wall %Us user %Ss system' lean "$out/Carry.lean"
sha256sum carry.rs smoke.py Carry.lean CarryProof.lean.in
(cd "$out" && sha256sum carry.mir carry.o)
