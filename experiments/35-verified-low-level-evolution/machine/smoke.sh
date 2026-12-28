#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "${KRAKEN35:-/tmp/kraken35}"
export KRAKEN35="$PWD" ELAN_TOOLCHAIN=leanprover/lean4:v4.37.1
export LEAN_PATH="$PWD/kraken/f354d1e3/.lake/build/lib/lean:$PWD"
time gcc -O2 -no-pie "$here/native.c" "$here/probe.S" -o sample
./sample
time python3 "$here/decode.py" sample caller35 add35
objcopy -O binary -j .probe sample section.bin
cp "$here/Smoke.lean" Smoke.lean
printf '\nexample : code35 = [%s] := rfl\n' "$(od -An -v -tu1 section.bin | xargs | tr ' ' ,)" >> Smoke.lean
printf '#eval test35 0x%s\n' "$(nm sample | awk '$3=="caller35" {print $1}')" >> Smoke.lean
time lean Smoke.lean
