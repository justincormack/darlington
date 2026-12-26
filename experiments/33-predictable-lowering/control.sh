#!/bin/bash
set -eu
W=$(realpath ../../.lake/e33)
for k in Bscalar Bvector Cscalar Casm Tscalar TMbaseR3 TMcarryR3; do
 d="$W/build/$k"
 mkdir -p "$d"
 case "$k" in
 Bscalar) cp ../27-*/bitmap/start.rs "$d/kernel.rs";;
 Bvector) cp ../28-compiler-decomposition/backend/vector.rs "$d/kernel.rs";;
 Cscalar) cp ../27-*/compact/start.rs "$d/kernel.rs";;
 Casm) gcc -c ../27-*/compact/matched.s -o "$d/leaf.o";;
 Tscalar) sed s/worker/work/g ../31-*/src/base.S >"$d/leaf.S"; gcc -c "$d/leaf.S" -o "$d/leaf.o";;
 TMbaseR3|TMcarryR3) [ -e "$d/leaf.o" ] || continue;;
 esac
 (cd "$d"
 if [ -e kernel.rs ];then rustc --crate-type=lib --edition=2021 -Cpanic=abort -Copt-level=3 -Ctarget-cpu=x86-64-v3 -Ccodegen-units=1 --emit=obj kernel.rs -o leaf.o;fi
 for p in 0 32; do ld -shared -z defs -z noexecstack -Bsymbolic --build-id=none -Ttext "$(printf %x $((8192+p)))" leaf.o -o "$p.so"; done)
done
