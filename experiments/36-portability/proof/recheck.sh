#!/bin/sh
set -eu
cd "$(dirname "$0")"
date -u
lean --version
sha256sum Model.lean recheck.sh ../contract.md
/usr/bin/time -f 'Lean elapsed %e s, user %U s, system %S s, max RSS %M KiB' \
  lean -DwarningAsError=true Model.lean
