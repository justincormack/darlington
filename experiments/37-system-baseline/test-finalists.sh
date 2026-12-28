#!/bin/bash
# No performance measurements run while tests are active.
set -euo pipefail
root=$(realpath "$1")
jobs=()
for patch in workers/*.patch; do
 id=$(basename "$patch" .patch)
 grep -q ",1,$id.patch$" workers/manifest.csv || continue
 d=$root/test-$id
 (
   cd "$d/redb"
   /usr/bin/time -f '%e %U %S %M' -o "$d/test.time" cargo test --locked -j 3 --lib --test basic_tests --test abort_tests --test cursor_tests > "$d/tests.log" 2>&1
 ) &
 jobs+=("$!")
done
for job in "${jobs[@]}"; do wait "$job"; done
for patch in workers/*.patch; do
 id=$(basename "$patch" .patch)
 grep -q ",1,$id.patch$" workers/manifest.csv || continue
 d=$root/test-$id
 cp "$d/test.time" data/evaluation/"$id"-test.time
 grep 'test result:' "$d/tests.log" > data/evaluation/"$id".tests
done
