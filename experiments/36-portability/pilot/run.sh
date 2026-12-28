#!/bin/bash
set -eu
cd "$(dirname "$0")"
p=../../../.lake/e35env/bin/python
bash build.sh > linked.txt
for b in x86-r x86-d arm-r arm-d; do
  cmd=()
  if [[ $b == arm* ]]; then cmd=(qemu-aarch64 -cpu cortex-a53 -L /usr/aarch64-linux-gnu); fi
  "${cmd[@]}" build/$b
  "$p" loop.py build/$b $b.json > "$b.evidence"
done
"$p" faults.py >faults.log
"$p" segment_control.py >after.log
