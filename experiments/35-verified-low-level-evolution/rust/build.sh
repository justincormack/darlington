#!/bin/bash
set -euo pipefail
out=$(realpath -m "${1:?supply an output directory}")
mkdir -p "$out"
cd "$(dirname "$0")"
rust=(rustc +1.99.1 --edition=2021 --crate-type=lib --target=x86_64-unknown-linux-gnu -Cpanic=abort -O)
"${rust[@]}" -Vv > "$out/rustc.txt"
grep -Fxq "commit-hash: 58cf8f9c35b355199727627d07ae34a4e2846d67" "$out/rustc.txt"
for version in base edited; do
    cfg=()
    if [[ "$version" = edited ]]; then cfg=(--cfg edited); fi
    "${rust[@]}" "${cfg[@]}" --print cfg > "$out/$version.cfg"
    "${rust[@]}" "${cfg[@]}" --emit="mir=$out/$version.mir,obj=$out/$version.o" pilot.rs
done
sha256sum pilot.rs build.sh > "$out/source.sha256"
(cd "$out" && sha256sum {base,edited}.{cfg,mir,o} > build.sha256)
