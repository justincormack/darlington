"""Replay the historical checker and adaptation, calibrating public controls."""
from pathlib import Path
import time,sys,subprocess
from inspect30 import L
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'29-portable-verification/compact'))
import blocks,assembly
from fixed import read,write,sha
out={}
for k in ('packed','dword','AD1'):
    raw=(L/(k+'.0')).read_bytes()
    obj=blocks.extract(raw)
    t=time.monotonic()
    try:
        blocks.check(obj,k if k!='AD1' else 'dword')
        status='ok'
    except StopIteration:
        status='unknown'
    out[k]=dict(result=status,wall=time.monotonic()-t,binary=sha(raw))
    if k=='AD1':
        assert status=='unknown'
        orig=read(blocks.D/'external.json.gz')['rows']['AD1']
        assert obj==orig['obj']
        assert assembly.adapt(orig)==65
        out['adaptation']=subprocess.check_output([sys.executable,assembly.__file__],text=True)
    else:
        assert status=='ok'
write(R/'data/pilot.json',out)
print(out)
