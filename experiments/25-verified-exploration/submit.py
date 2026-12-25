"""Timestamp a proof attempt in the ordinary Lean packet."""
from pathlib import Path
import time,subprocess as sp,json,os
src=Path('Proof.lean').read_text()
t=time.monotonic()
p=sp.run(['lean','-j1','Proof.lean'],env=dict(os.environ,LEAN_PATH='.'),capture_output=True,text=True)
elapsed=time.monotonic()-float(Path('origin').read_text())
print(p.stdout[-1500:],p.stderr[-500:],p.returncode,elapsed)
with open('history','a') as f:
    print(json.dumps(dict(elapsed=elapsed,wall=time.monotonic()-t,src=src,code=p.returncode,log=p.stdout[-1500:])),file=f)
