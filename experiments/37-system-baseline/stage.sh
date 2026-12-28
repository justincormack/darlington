#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
root=$(realpath "$1")
for arm in A1 B1 B2 A2 C; do
  d=$root/$arm
  mkdir "$d"
  cp -r "$root/base/"{redb,src,Cargo.lock,Cargo.toml,pair.py} "$d"
  cp "$root/base/target/release/client37" "$d/ref"
  cp client/TASK.md "$d"
  if [[ $arm != A* ]]; then cp data/profile.txt "$d"; fi
  if [[ $arm = C ]]; then cp data/pilot* "$d"; fi
  (
    cd "$d"
    git init -q -b "$arm"
    git config user.name "Experiment 37"
    git config user.email "storage@example.invalid"
    git add redb/src src Cargo* pair.py
    git commit -qm "Pinned baseline"
    git tag baseline
  )
done
