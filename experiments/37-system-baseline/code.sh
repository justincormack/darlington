#!/bin/bash
# Addresses and sizes of selected emitted symbols in the timed images.
set -euo pipefail
for b in "$1"/{base,test-*}/target/release/client37; do
  echo "${b#"$1"/} $(sha256sum "$b"|cut -d' ' -f1)"
  nm -nS "$b" | rustfilt |grep -E 'Btree<u64, &\[u8\]>>::get$|u64 as redb::types::Key>::compare$|BtreeCursorRange<u64, &\[u8\]>>::next_from_inner$|table::Range<u64, &\[u8\]> .*Iterator>::next$| client37::main$'
done
