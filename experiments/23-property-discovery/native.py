"""Build and check Lean workers with a fresh external proof module."""
from session import *
from probe import instrument,counters
import statistics as st

CHECK=(PREV.parent/'21-verified-development/Check.in').read_text().replace('EXAMPLES','example : Goal target := answer').replace('ROOTS','`target,`answer')

def run(d,*args):
    p=subprocess.run(args,cwd=d,text=True,capture_output=True,timeout=60,
                     env=dict(os.environ,ELAN_TOOLCHAIN=TOOL,LEAN_PATH='.'))
    if p.returncode:raise RuntimeError((d,args,p.stdout[-1300:],p.stderr[-600:]))
    return p

def build(d,src,spec,main,task,proof,probe=True):
    d.mkdir(exist_ok=True,parents=True)
    for name,text in [('Solution',src),('Spec',spec),('Main',main),('Check',CHECK)]:
        (d/(name+'.lean')).write_text(text)
    for name in ['Spec','Solution','Main']:
        run(d,'lean','-j1','-o',name+'.olean','-c',name+'.c',name+'.lean')
    ax=None
    if proof:
        log=run(d,'lean','-j1','Check.lean').stdout
        assert log.endswith('ACCEPT\n')
        ax=[l for l in log.splitlines() if l.startswith('AX')]
    run(d,'leanc','-O3','Spec.c','Solution.c','Main.c','-o','bench')
    if probe:
        sensor,driver=instrument((d/'Solution.c').read_text(),(d/'Main.c').read_text(),task)
        (d/'Sensor.c').write_text(sensor)
        (d/'Driver.c').write_text(driver)
        run(d,'leanc','-O3','Spec.c','Sensor.c','Driver.c','-o','probe')
    return dict(files=files(d),ax=ax)
