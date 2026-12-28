#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p build
for isa in x86 arm; do
  cc=gcc; target=x86_64-unknown-linux-gnu
  if [ "$isa" = arm ]; then cc=aarch64-linux-gnu-gcc; target=aarch64-unknown-linux-gnu; fi
  rustc --target "$target" --crate-type lib --emit=obj -Cpanic=abort -O step.rs -o build/$isa-r.o
  "$cc" -c "$isa.S" -o build/$isa-d.o
  for id in r d; do
    "$cc" -no-pie -O2 smoke.c build/$isa-$id.o -o build/$isa-$id
    "${cc%gcc}objdump" -d --disassemble=step build/$isa-$id
  done
done
