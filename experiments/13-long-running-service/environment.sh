#!/bin/bash
set -eu
W=../../.lake/rust13
{
    uname -srm
    lscpu | grep -E '^Model name|^CPU\(s\)|^Thread|^Core'
    lscpu -e=CPU,CORE
    rustc +1.99.1 -vV
    cargo +1.99.1 -V
    perf --version
    ldd --version | head -1
    python3 -c 'import numpy,sys;print(sys.version,numpy.__version__)'
    git -C "$W/src" rev-parse HEAD
    sha256sum "$W/src/Cargo.lock" service.toml replay.rs "$W/replay"
} | sed 's/ *$//' >data/environment.txt
