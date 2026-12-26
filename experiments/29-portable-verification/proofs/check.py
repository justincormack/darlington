"""Record a batch. The evaluator rebuilds each submitted source independently."""
from pathlib import Path
import json, re, resource, subprocess, sys, time, os

def forbidden(src):
    return re.search(r'\b(sorry|admit|axiom|native_decide|unsafe|import|opaque|run_tac|run_cmd|macro|syntax|elab|extern|implemented_by|set_option|partial|initialize)\b|#',src)

def check(src, names, goals, base='import Spec', audit=False):
    if not names or forbidden(src) or not set(names) <= goals.keys():
        return dict(ok=False, log='Check target names or prohibited code.', cpu=0)
    code=base+'\n'+src+'\n'
    for name in names:
        code+=f'example : {goals[name]} := @{name}\n#print axioms {name}\n'
    if audit:
        for name in sorted(set(re.findall(r'^theorem (\w+)',code,re.M))):
            code+='#print '+name+'\n'
    Path('Batch.lean').write_text(code)
    r=subprocess.run(['lean','-j1','Batch.lean'],capture_output=True,text=True,env=os.environ|{'LEAN_PATH':'.'})
    result=r.stdout+r.stderr
    axes=re.findall(r"depends on axioms: \[([^\]]*)\]",result)
    ok=(r.returncode==0 and len(axes)+result.count('does not depend on any axioms')==len(names)
        and all(set(a.split(', ')) <= {'propext','Classical.choice','Quot.sound'} for a in axes))
    return dict(ok=ok,log=result)

def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

if __name__=='__main__':
    names=sys.argv[1:]
    goals=json.loads(Path('targets.json').read_text())
    src=Path('Work.lean').read_text()
    start=time.monotonic()
    r=check(src,names,goals)
    end=time.monotonic()
    r.update(src=src,names=names,elapsed=end-float(Path('origin').read_text()),cpu=cpu(),wall=end-start)
    with Path('attempts').open('a') as f:
        print(json.dumps(r),file=f)
    print(r['log'][:3000], 'PASS' if r['ok'] else 'FAIL',round(r['elapsed'],2),'seconds elapsed')
