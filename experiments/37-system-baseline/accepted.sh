#!/bin/bash
# Reconstruct the inherited system in an empty directory outside the repository.
set -euo pipefail
cd "$(dirname "$0")"
out=$(realpath -m "${1:?supply a new checkout directory}")
id=$(cat accepted.txt)
./prepare.sh "$out"
cp "$out/target/release/client37" "$out/ref"
git -C "$out" apply "$PWD/workers/$id.patch"
cargo build --release --locked --manifest-path "$out/Cargo.toml"
echo "$(cat data/confirmation/"$id".sha256)  $out/target/release/client37" | sha256sum -c -
