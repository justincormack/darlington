#!/bin/bash
# Post-review diagnostics on separate target directories, no timed workloads in flight.
set -euo pipefail
root=$(realpath "$1")
mkdir -p data/review
for tag in base test-{A1,A2,B1,B2}cp3; do
  d="$root/$tag"
  out=data/review/"$tag".txt
  deps="$d/target/release/deps"
  lib=("$deps"/libredb-*.rlib)
  rustc --edition=2024 -O -L dependency="$deps" --extern redb="${lib[0]}" followup.rs -o "$d/followup"
  tmp=$(mktemp -d)
  "$d/followup" "$tmp/db"
  unlink "$tmp/db"
  rmdir "$tmp"
  echo 'Retained guards, mixed ends, delete, abort, reopen and multimap OK' > "$out"
  if cargo clippy --locked --lib --manifest-path "$d/redb/Cargo.toml" >"$d/clippy.log" 2>&1; then
    echo 'Clippy exit 0' >>"$out"
  else
    grep -E '^error|^ *--> src/' "$d/clippy.log" >>"$out"
  fi
done
