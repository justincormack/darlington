#!/bin/bash
# Sensitivity only, after the confirmation decision. As in experiment 10.
set -euo pipefail
root=$(realpath "$1")
id=$2
out=data/layout
mkdir -p "$out"
for tag in base test-"$id"; do
  tmp=$root/layout-$tag
  mkdir "$tmp"
  cp -r "$root/$tag/"{Cargo.toml,Cargo.lock,src} "$tmp"
  mkdir "$tmp/redb"
  cp -r "$root/$tag/redb/"{Cargo.toml,src,build.rs} "$tmp/redb"
done
for n in 4 20 36 52; do
  note=$(printf '37%.0s' $(seq "$n"))
  for tag in base test-"$id"; do
    tmp=$root/layout-$tag
    cargo rustc --release --locked --manifest-path "$tmp/Cargo.toml" --bin client37 -- -C "link-arg=-Wl,--build-id=0x$note"
    bin=$tmp/target/release/client37
    nm -nS "$bin" | rustfilt |grep -E 'Btree<u64, &\[u8\]>>::get$|BtreeCursorRange<u64, &\[u8\]>>::next_from_inner$| client37::main$' > "$out/$n-$tag.txt"
  done
  taskset -c 5 python3 client/pair.py "$root/layout-base/target/release/client37" "$root/layout-test-$id/target/release/client37" 41 51 3 > "$out/$n.csv"
done
