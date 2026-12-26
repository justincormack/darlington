"""Public development checks. Takes the repository as working directory."""
from pathlib import Path
import copy, json, subprocess, sys, tempfile
from time import perf_counter

here=Path(__file__).resolve().parent
def run(case,name,expect,*args):
    before=perf_counter()
    p=subprocess.run([sys.executable,str(here/'check.py'),f'.lake/e31/{case}/0.so',*args],
                     capture_output=True,text=True)
    report=json.loads(p.stdout)
    print(json.dumps(dict(case=case,name=name,elapsed=perf_counter()-before,
                          **{k:(v[:350] if k=='reason' else v) for k,v in report.items()})),flush=True)
    if report['result']!=expect or (p.returncode==0)!=(expect=='expression'):
        raise RuntimeError(name)
with tempfile.TemporaryDirectory(dir='.lake/e32/kernel') as tmp:
    cert=Path(tmp)/'c.json'
    for case in ('R3','R1'):
        run(case,'fresh','expression','--emit',cert)
        run(case,'unchanged','expression','--replay',cert)
    base=json.loads(cert.read_bytes())
    for name in ['missing op','stale model','wrong binding','malformed','wrong lane proof',
                 'wrong worker','wrong claim']:
        rec=copy.deepcopy(base)
        der=rec['derivation']
        case='R1'
        extra=[]
        if name=='missing op': del rec['image']['ops'][1]
        if name=='stale model': rec['image']['model']='0'*64
        if name=='wrong binding': der['carry']=7
        if name=='malformed': der['out'][0][1][0]=['addq']
        if name=='wrong lane proof': der['out'][0][1].reverse()
        if name=='wrong worker': case='R3'
        if name=='wrong claim': extra=['--scan']
        cert.write_text(json.dumps(rec))
        run(case,name,'unresolved','--replay',cert,*extra)
