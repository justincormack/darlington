#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
E=../../35-verified-low-level-evolution/library
P=../../../.lake/e35env/bin/python
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/time -f 'Lean wall/user/sys %e %U %S' lean -DwarningAsError=true "$E/Library.lean"
/usr/bin/time -f 'Rebuild wall/user/sys %e %U %S' "$P" - "$E" <<'PY'
import sys, json, hashlib
from pathlib import Path
bench=Path(sys.argv[1])/'bench'
sys.path.insert(0,str(bench))
import run
for i,b in enumerate(json.loads((bench/'evolution.json').read_text())['builds'][6:8],6):
    src=bench/b['source']
    out=Path(f'build/{i}')
    run.build(src,out)
    for f,expected in [(src,b['sha256']), (out/'worker.o',b['obj'])]+[
            (out/n,b[n]['sha256']) for n in ('bench0','bench32')]:
        digest=hashlib.sha256(f.read_bytes()).hexdigest()
        print(f,digest)
        assert digest==expected
PY
/usr/bin/time -f 'Verify wall/user/sys %e %U %S' "$P" "$E/check.py" build/{6,7}/bench{0,32}
