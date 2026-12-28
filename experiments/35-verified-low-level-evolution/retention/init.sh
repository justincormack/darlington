#!/bin/bash
set -eu
cd "$(dirname "$0")"
for arm in B1 B2 B3; do
    (cd $arm
     export LEAN_PATH=.
     lean -o Given.olean Given.lean
     for f in Base Edit1 Edit2; do
         lean --root=.. -o $f.olean ../$f.lean
     done)
done
