#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -c 0
P=../../../.lake/e35env/bin/python
./build.sh |diff - builds.txt
lean -DwarningAsError=true Model.lean
for f in asm-base asm-edited rust-base rust-edited; do
    ../machine/decode.py "$f" $(nm -S "$f" |awk '/35$/ {print $4}') > "$f.decode"
done
"$P" prove.py asm-base asm-edited rust-base rust-edited > paths.json
"$P" tests.py > checks.json
