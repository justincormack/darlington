#!/bin/bash
# Run from library. Write fresh checks under the ignored build/ directory.
set -euo pipefail
p=../../../.lake/e35env/bin/python
mkdir -p build
python3 rebuild.py
lean -DwarningAsError=true -o build/Library.olean Library.lean
LEAN_PATH=build lean -DwarningAsError=true Expanded.lean
"$p" faults.py bench/build/1/bench0
"$p" alias-audit.py
for name in baseline search evolution; do
    "$p" audit.py "$name" >"build/$name.jsonl"
done
"$p" check.py --expanded bench/build/search/8/bench{0,32}
python3 - <<'PY'
from pathlib import Path
import json
for name,n in [('baseline',28), ('search',196), ('evolution',274)]:
    data=[json.loads(line) for line in Path('build',name+'.jsonl').read_text().splitlines()]
    assert len(data)==n,(name,len(data))
    failed=[(r[0],r[1],r[2]) for r in data if r[-2]!='ok']
    expected=[] if name!='search' else [(8,'bench0','poly'),(8,'bench32','poly')]
    assert failed==expected,(name,failed)
    print(name,len(data),'checks including',len(failed),'expected refusals')
PY
