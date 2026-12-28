#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
p=../../../.lake/e35env/bin/python
export PYTHONDONTWRITEBYTECODE=1
out=${1:?evidence directory}
mkdir -p "$out"
: > "$out/links.log"
check() {
  local tag=$1 binary=$2 map=$3
  printf '%s %s %s\n' "$tag" "$binary" "$map" | tee -a "$out/links.log"
  "$p" loop.py "$binary" "$map" > "$out/$tag.evidence"
}
for worker in A B C D; do
  base=../workers/$worker/base
  for layout in 0 32; do
    check "$worker-x86-$layout" "$base/build/x86_64/bench$layout" "$worker-x86.json"
    check "$worker-arm-$layout" "$base/build/aarch64/bench$layout" "$worker-arm.json"
  done
done
for layout in 0 32; do
  check A-x86-2-$layout ../workers/A/base/build2/x86_64/bench$layout A-x86-2.json
  check A-arm-1-$layout ../workers/A/base/port.control/bench$layout A-arm-1.json
  check B-arm-2-$layout ../workers/B/base/port2/build/aarch64/bench$layout B-arm-2.json
done
check C-arm-1-0 ../workers/C/base/port.bench0.control C-arm-1.json
for name in x86-r x86-d arm-r arm-d; do
  check "$name" "../pilot/build/$name" "../pilot/$name.json"
done
"$p" controls.py > "$out/controls.log"
"$p" summarize.py "$out" "$out/links.log" > "$out/summary.tsv"
