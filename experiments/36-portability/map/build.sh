#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p build
cp ../pilot/build/x86-d base
sed -e 's/%r9/%r11/g' -e 's/xor %eax,%eax/xor %eax,%eax\n    nop/' ../pilot/x86.S >build/edit.S
gcc -O2 -no-pie ../pilot/smoke.c build/edit.S -o edit
./edit
sha256sum base edit
