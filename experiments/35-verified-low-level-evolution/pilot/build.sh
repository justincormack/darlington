#!/bin/bash
set -eu
cd "$(dirname "$0")"
../rust/build.sh "$PWD/rust-build"
for version in base edited; do
    flags=""
    if [ "$version" = edited ]; then flags=-DEDITED; fi
    gcc -c $flags sum.S -o sum-$version.o
    gcc -O2 -no-pie sum-$version.o driver.c -o asm-$version
    gcc -O2 -no-pie rust-build/$version.o driver.c -o rust-$version
    for lang in asm rust; do
        sha256sum $lang-$version
        nm -S $lang-$version |grep 35
    done
done
for version in base edited; do
    flags=""
    if [ "$version" = edited ]; then flags=-DEDITED; fi
    gcc -O2 -no-pie sum-$version.o guard.c guard.S -o asm-guard-$version
    gcc -O2 -no-pie rust-build/$version.o guard.c guard.S -o rust-guard-$version
done
