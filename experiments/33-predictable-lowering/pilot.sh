#!/bin/bash
set -eu
L=$(dirname "$(rustc --print target-libdir)")/bin
p=../../.lake/e33/pilot
mkdir -p "$p"
rustc --crate-type lib --edition=2021 -Cpanic=abort -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cno-prepopulate-passes --emit=llvm-ir primitive.rs -o "$p/H.ll"
clang-19 -march=x86-64-v3 -O3 -Xclang -disable-llvm-passes -S -emit-llvm primitive.c -o "$p/E.ll"
for key in H E; do
  "$L/opt" -mcpu=x86-64-v3 -verify-each -passes='always-inline,function(sroa,instcombine,simplifycfg)' "$p/$key.ll" -S -o "$p/$key-M.ll"
  "$L/opt" -mcpu=x86-64-v3 -verify-each -passes='always-inline,function(sroa,instcombine,simplifycfg),cgscc(inline),function(sroa,instcombine,simplifycfg),globaldce' "$p/$key.ll" -S -o "$p/$key-R.ll"
done
echo 'key defs calls_excluding_intrinsics alloca'
for f in "$p"/*.ll; do
  echo "$(basename "$f") $(grep -c ^define "$f") $(grep 'call ' "$f"|grep -vc '@llvm\.') $(grep -c ' alloca ' "$f")"
done
