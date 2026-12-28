#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
out=$(realpath -m "${1:?supply an empty work directory}")
mkdir -p "$out"
test ! -e "$out/redb"
cp -r client/. "$out/"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
curl -fsSL https://static.crates.io/crates/redb/redb-5.0.1.crate >"$tmp"
echo "ef6032b210f6fbd634cb44e40f960d25b7b48f93f7e6a7d4b4e30692f5c7717c  $tmp" | sha256sum -c -
mkdir "$out/redb"
tar xf "$tmp" --strip-components=1 -C "$out/redb"
rm "$out/redb/rust-toolchain"
cd "$out"
cargo build --release --locked
