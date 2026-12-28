#!/bin/bash
# Recheck the recorded experiment. Keep fresh observations under build/raw.
set -euo pipefail
cd "$(dirname "$0")"
P=../../../.lake/e35env/bin/python
export PYTHONDONTWRITEBYTECODE=1
out=build/raw
mkdir -p "$out"
{
    uname -srm
    lscpu | grep 'Model name'
    rustc -vV
    lean --version
    for tool in gcc ld objdump aarch64-linux-gnu-gcc aarch64-linux-gnu-ld aarch64-linux-gnu-objdump qemu-aarch64; do
        "$tool" --version | sed -n '1p'
    done
    "$P" - <<'PY'
import sys, importlib.metadata as m
print(sys.version)
for pkg in ('triton-library','pyelftools','capstone'):
    print(pkg,m.version(pkg))
PY
} > "$out/tools.txt"
bash baseline.sh > "$out/baseline.txt" 2>&1
bash build.sh > "$out/build.txt" 2>&1
links=(build/{amd64,arm64}/{rust,asm})
"$P" test.py > "$out/tests.txt"
"$P" decode.py "${links[@]}" > "$out/decode.txt"
/usr/bin/time -f 'machine checks wall/user/sys %e %U %S' -o "$out/effort.txt" \
    "$P" audit.py "${links[@]}" > "$out/checks.jsonl"
/usr/bin/time -a -f 'faults wall/user/sys %e %U %S' -o "$out/effort.txt" \
    "$P" faults.py > "$out/faults.jsonl"
"$P" compare.py
