#!/bin/bash
# Stage reserve builds at the original checker paths in an isolated directory.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
dest=$(mktemp -d "$root/build/check.XXXXXXXX")
mkdir -p "$dest/x/y"
ln -s "$root/../../.lake" "$dest/.lake"
cd "$dest/x/y"
cp -r "$root/repair" .
ln -s "$root/pilot" pilot
for a in A B C D; do
  mkdir -p workers/$a/base
  ln -s "$root/build/early/${a}base" workers/$a/base/build
done
ln -s "$root/build/early/Aretry" workers/A/base/build2
ln -s "$root/build/early/Acommon/aarch64" workers/A/base/port.control
mkdir -p workers/B/base/port2
ln -s "$root/build/early/Bretry" workers/B/base/port2/build
ln -s "$root/build/early/Ccommon/aarch64/bench0" workers/C/base/port.bench0.control
cd repair
sha256sum -c freeze.sha256
bash run.sh "$dest/log"
for p in "$dest"/log/*.evidence; do
   python3 - "$p" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1])
a,b=[json.loads(f.read_text()) for f in (p,pathlib.Path("evidence")/p.name)]
assert a["sha256"]==b["sha256"] and a["map"]==b["map"]
PY
done
echo "$dest/log"
