#!/bin/sh
set -eu
W=../../.lake/rust12
{
    uname -srm
    lscpu
    rustc +1.99.1 -vV
    cargo +1.99.1 -V
    "$(rustc +1.99.1 --print sysroot)/lib/rustlib/x86_64-unknown-linux-gnu/bin/llvm-profdata" --version
    perf --version
    ldd --version | head -1
    dpkg-deb -f "$W"/bolt-19*.deb Version
    sha256sum "$W"/bolt-19*.deb "$W"/corpus.tar.gz "$W"/rg/Cargo.lock
    git -C "$W"/rg rev-parse HEAD
    cat /sys/devices/system/cpu/cpu${BENCH_CPU:-4}/topology/thread_siblings_list
} | sed 's/ *$//' >data/environment.txt
