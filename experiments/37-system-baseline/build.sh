#!/bin/bash
# Run in experiment directory. Both development builds and replays use the same cargo settings.
set -euo pipefail
root=$(realpath "$1")
shift
out=data/evaluation
mkdir -p "$out"
for patch in "$@"; do
  id=$(basename "$patch" .patch)
  d=$root/test-$id
  mkdir "$d"
  cp -r "$root/base/"{src,redb,Cargo.lock,Cargo.toml} "$d"
  git -C "$d" apply --whitespace=nowarn "$PWD/$patch"
  sha256sum "$patch" | cut -d' ' -f1 > "$d/patch-hash"
  flock /tmp/darl37-timing.lock /usr/bin/time -o "$out/$id.build" -f '%e %U %S %M' cargo build --locked --release --manifest-path "$d/Cargo.toml"
  flock /tmp/darl37-timing.lock /usr/bin/time -o "$out/$id.challenge" -f '%e %U %S %M' bash challenge.sh "$d" "$root/base"
done
