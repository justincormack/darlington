#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p .build/Sparse
cp ../../02-property-driven-updates/Sparse/{Core,Proof,Caller}.lean .build/Sparse/
cp ../../02-property-driven-updates/Check.lean Batch.lean .build/
root=$(lean --print-prefix)
(
cd .build
export LEAN_PATH=.
for name in Sparse/Core Sparse/Proof Sparse/Caller Batch; do
  lean -o "$name.olean" -c "$name.c" "$name.lean"
  gcc -O3 -DNDEBUG -fPIC -I"$root/include" -c "$name.c" -o "$name.o"
done
lean --run Check.lean
grep 'LEAN_EXPORT.* batch34(' Batch.c
gcc -O3 -DNDEBUG -fPIC -I"$root/include" -c ../api.c
echo '.text; .balign 32; .space 32, 0x90; .section .note.GNU-stack,"",@progbits' | as -o pad.o
for link in b b2; do
    pad=""
    if [ "$link" = b2 ]; then pad=pad.o; fi
    gcc -shared -Wl,-z,defs -Wl,-rpath,"$root/lib/lean" -L"$root/lib/lean" $pad Sparse/*.o Batch.o api.o -lleanshared -o "../lib$link.so"
    nm -D "../lib$link.so" | grep -E ' T sparse_(current|snapshot)$'
done
)
lean --version
gcc --version | head -1
sha256sum .build/Sparse/*.lean .build/Sparse/*.c .build/Batch.c .build/Check.lean Batch.lean api.c "$root/lib/lean/libleanshared.so" libb*.so
LEAN_PATH=.build lean Length.lean
sha256sum Length.lean
