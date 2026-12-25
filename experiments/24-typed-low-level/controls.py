"""Test the link probe at boundaries that the 23 direct source probe misses."""
import baseline, meter
from native import run,sha,files,WORK,TOOL,write,read
from pathlib import Path
import re,sys,subprocess
ROOT=baseline.ROOT
DATA=baseline.DATA

def witness():
    d=WORK/'witness'
    d.mkdir(exist_ok=True)
    (d/'Witness.lean').write_bytes((ROOT/'Witness.lean').read_bytes())
    run(d,'lean','-c','Witness.c','Witness.lean')
    s=(d/'Witness.c').read_text()
    p,n=re.subn(r'(\w+) = l_last\([^;]*;',lambda m:'start_meter();\n'+m[0]+f'\nend_meter(lean_ctor_get({m[1]},0));',s)
    assert n==1
    (d/'Driver.c').write_text('extern void start_meter(void); extern void end_meter(void *);\n'+p)
    run(d,'leanc','-O3','Driver.c',str(ROOT/'Meter.c'),*meter.WRAP,'-o','probe')
    return dict(events=meter.counters(run(d,'./probe').stderr),files=files(d))

def check_old(name):
    d=WORK/'mechanism'/name
    (d/'Observe.c').write_text(meter.driver((d/'Main.c').read_text(),'old'))
    run(d,'leanc','-O3','Spec.c','Solution.c','Observe.c',str(ROOT/'Meter.c'),*meter.WRAP,'-o','wide')
    results={}
    for n in (128,512,2048):
        r=run(d,'./wide',str(n))
        assert [l.split()[:2] for l in r.stdout.splitlines()]==[l.split()[:2] for l in run(d,'./bench',str(n)).stdout.splitlines()]
        results[n]=meter.counters(r.stderr)
    return dict(events=results,sha=sha((d/'wide').read_bytes()))

def collect():
    root=Path(subprocess.check_output(['lean','--print-prefix'],text=True).strip())
    out=dict(tool=TOOL,files={p:sha((root/p).read_bytes()) for p in ('lib/lean/libleanrt.a','include/lean/lean.h')})
    out['witness']=witness()
    for k in ('late','eager','empty','full'):out[k]=check_old(k)
    write(DATA/'controls.json',out)

if __name__=='__main__':
    if '--check' not in sys.argv:collect()
    v=read(DATA/'controls.json')
    x,=v['witness']['events']
    assert x['capacity']==270 and x['live']==68 and x['copied']==67 and not x['mismatch']
    for k in ('late','eager','empty','full'):
        print(k,v[k]['events']['2048'])
        for n,rs in v[k]['events'].items():
            assert all(not r['mismatch'] for r in rs)
            if k=='late':assert [r['copied'] for r in rs]==[0,int(n)]
            if k=='eager':assert all(r['copied']>=int(n)*(int(n)-6) for r in rs)
