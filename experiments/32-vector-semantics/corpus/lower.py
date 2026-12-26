"""Replay from frozen sources, in isolation from author commissioning."""
from pathlib import Path
import sys, time, subprocess as sp, json, resource
from commission import ROOT, assign, session
public=ROOT.parents[1]/'31-producer-evidence'
sys.path.append(str(public))
import build
build.W=session.WORK
sources={k:ROOT/'src'/f'{k}.{e}' for k,e in assign.items()}
for k in ['base','R1','R3']:
    sources[k]=public/'src'/(k+('.S' if k=='base' else '.rs'))
sources['vector']=ROOT.parents[1]/'28-compiler-decomposition/backend/vector.rs'
D=ROOT/'data'
def lower(k):
    p=sources[k]
    if k in assign:
        a=session.read(D/f'{k}.json.gz')
        assert a['watched']['saved']==p.read_text()
        assert a['received_ns'] < time.time_ns()
    for opt in (['3','1'] if p.suffix in ('.rs','.ll') and k in assign else ['3']):
        key=k+('v' if opt=='1' else '')
        f=D/(key+'.json')
        start=time.time_ns()
        before=resource.getrusage(resource.RUSAGE_CHILDREN)
        out=build.build(key,p,opt)
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        out.update(start_ns=start,elapsed=(time.time_ns()-start)/1e9,
                   cpu_s=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,
                   build_sha=session.sha(Path(build.__file__).read_bytes()),
                   tools={t:sp.check_output([t,'--version'],text=True).splitlines()[0] for t in ('ld','gcc','rustc','clang-19')})
        if f.exists():
            orig=session.read(f)
            for field in ('hash','pads','commands','build_sha'):
                assert orig[field]==json.loads(json.dumps(out[field])),(k,field)
        else:session.write(f,out)
        print(key,out['pads'][0],flush=True)
if __name__=='__main__':
    for k in (sys.argv[1:] or sources): lower(k)
