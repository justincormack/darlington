#!/bin/bash
# Rebuild in a disposable sibling directory so the recorded samples stay frozen.
set -euo pipefail
cd "$(dirname "$0")"
scratch=$(mktemp -d ../.34-check-XXXXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
cp -r . "$scratch/"
(
cd "$scratch"
rm -f compact/*.so sparse/*.so
rm -rf sparse/.build
export PYTHONDONTWRITEBYTECODE=1
python3 compact/build.py > compact/rebuilt.json
bash sparse/build.sh > sparse/rebuilt.txt
python3 reservation/pilot.py
python3 reservation/pilot.py "$PWD/reservation/rebuilt.json"
python3 review.py
python3 deliveries.py
python3 replay.py
python3 diagnose.py
python3 edits.py
python3 score/summarize.py
)
python3 - "$scratch" <<'PY'
import json, sys
from pathlib import Path
base=Path(sys.argv[1])
def pair(p):
    return [json.loads((d/p).read_text()) for d in (Path('.'),base)]
for p in ['data/plans.json','score/summary.csv','score/sites.csv']:
    assert Path(p).read_bytes()==(base/p).read_bytes(),p
a,b=pair('data/replay.json')
for k in ('links','nominations','replay','controls'):
    assert a[k]==b[k], k
for k in a['routes']:
    assert a['routes'][k]['outputs']==b['routes'][k]['outputs']
a,b=pair('data/edits.json')
for log in (a,b):
    for key in ('source','explicit','G','A'):
        for entry in log[key]:
            del entry['us']
assert a==b
a,b=pair('data/ablation.json')
assert [x[:-1] for x in a]==[x[:-1] for x in b]
print('Worker identities, proofs, choices, edit results and native summaries reproduced.')
PY
