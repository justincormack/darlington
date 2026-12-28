#!/bin/bash
set -euo pipefail
d=$1
deps="$d/target/release/deps"
lib=("$deps"/libredb-*.rlib)
test "${#lib[@]}" = 1
rustc --edition=2024 -O -L dependency="$deps" --extern redb="${lib[0]}" unusual.rs -o "$d/unusual"
tmp=$(mktemp -d)
"$d/unusual" "$tmp/test"
if [[ $# -gt 1 ]]; then "$2/unusual" "$tmp/test"; fi
unlink "$tmp/test"
rmdir "$tmp"
