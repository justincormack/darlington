#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
lean --version | grep -F 6be762c4573d467cf3159beda61a8e74cc269a36
python3 --version
sha256sum -c evidence/source.sha256
/usr/bin/time -f 'build %es wall %Us user %Ss system' ./build.sh "$out"
cmp evidence/build.sha256 "$out/build.sha256"
for file in base.cfg edited.cfg base.mir edited.mir rustc.txt; do
    cmp "evidence/$file" "$out/$file"
done
if [[ -d ../pilot/rust-build ]]; then
    for file in {base,edited}.{cfg,mir,o}; do
        cmp "../pilot/rust-build/$file" "$out/$file"
    done
    echo 'Matched pilot/rust-build for both variants'
fi
/usr/bin/time -f 'extract %es wall %Us user %Ss system' python3 extract.py "$out" > "$out/Extracted.lean"
cmp Extracted.lean "$out/Extracted.lean"
sha256sum ../pilot/Model.lean RustOps.lean extract.py Extracted.lean Proof.lean
cp ../pilot/Model.lean RustOps.lean Proof.lean "$out/"
cd "$out"
export LEAN_PATH=$PWD
for f in Model RustOps Extracted Proof Proof; do
    /usr/bin/time -f "$f %es wall %Us user %Ss system" lean +leanprover/lean4:v4.37.1 -DwarningAsError=true -o "$f.olean" "$f.lean"
done
