"""Matched runtime jobs, held copies, correctness and output commitments."""
from inputs import *
from build import binary,dest
from functools import cache
sys.path.insert(0,str(P.parent))
import edge12,common12
sys.path.pop(0)
edge12.WORK=common12.WORK=W
edge12.ENV=ENV
BASIC=['cheap','release','thin']
STATES=['clean','caller','inner']
INFO=load(D/'inputs.json')
def cases(app):
    if app=='rg':return [copy+'-'+k for copy in ['one','two'] for k in RG_JOBS]
    if app=='grid':return [x[0] for x in GRID]
    return ['ucd']
def variants_for(app,m,profiles):
    return {v+'-'+p:binary(app,v,p,m) for v in 'OID' for p in profiles}
def intact(app):
    if app=='grid':
        for k,x in INFO['grid'].items():assert sha(W/k)==x['sha']
    if app=='rg':
        for k in ['one','two']:assert ident(W/k/'src')==INFO['rg'][k]
    if app=='unicode':
        for k,items in INFO['unicode'].items():
            assert {f:sha(W/k/'unicode-downloads'/f) for f in UCD}==items
@cache
def wire(key):return (W/key).read_bytes()
def grid_call(exe,key):
    r=INFO['grid'][key]
    _,caller,w,s,kind,q,left,n=r['case']
    p=sp.run([exe,'service','direct',caller,str(w),str(q),str(left),str(n)],
              input=wire(key),env=ENV,capture_output=True,check=True)
    ns,*_,h=map(int,p.stdout.split())
    assert h==(r['expect']*n)%(1<<64) and not p.stderr,(key,exe,h)
    return ns/n,h
def invoke(app,exe,k,check=False):
    if app=='grid':
        ns,h=grid_call(exe,k)
        return h if check else ns
    if app=='rg':
        pop,job=k.split('-')
        args=['--no-config','--no-ignore-parent','--threads','1','--color','never','--no-heading',
              '--block-buffered','-H','-n',*RG_JOBS[job],'src']
        cwd=W/pop
        code=int(job=='miss')
    else:
        args=['table.rs']
        code=0
        cwd=W/k
        if check:(cwd/'table.rs').unlink(missing_ok=True)
    sink=sp.PIPE if check else sp.DEVNULL
    start=time.perf_counter_ns()
    p=sp.run([exe,*args],cwd=cwd,env=ENV,stdout=sink,stderr=sink)
    ns=time.perf_counter_ns()-start
    assert p.returncode==code,(exe,k,p.returncode,p.stderr)
    if not check:return ns
    r=dict(status=code,stdout=digest(p.stdout),bytes=len(p.stdout),stderr=digest(p.stderr))
    if app=='unicode':r['table']=sha(cwd/'table.rs')
    if app=='rg':assert not p.stderr and bool(p.stdout)==(job!='miss')
    return r

def more(app,exe):
    if app=='grid':
        tests=(E.parent/'06-rust-grid/cases.jsonl').read_text().splitlines()
        for line in tests:
            c=json.loads(line)
            args=['service','direct',c['caller'],str(c['w']),str(c['q']),str(c['left']),'test']
            p=sp.run([exe,*args],input=('\n'.join(c['wire'])+'\n').encode(),env=ENV,capture_output=True,check=True)
            rows=list(map(json.loads,p.stdout.splitlines()))
            assert [rows[:6],*rows[6:]]==c['expected']
        return len(tests)
    if app=='rg':
        return [[s,digest(b),digest(e)] for s,b,e in edge12.edges(exe,W/'edge')]
    return invoke(app,exe,'fallback',True)

def diagnostic(app,exe,mode):
    if app=='rg':
        # No reader. Ripgrep should treat EPIPE as a successful early stop.
        r,w=os.pipe()
        os.close(r)
        try:
            p=sp.run([exe,'--no-config','-j1','-F','    ','src'],env=ENV,cwd=W/'one',stdout=w,stderr=sp.PIPE)
        finally:os.close(w)
        assert not p.returncode and not p.stderr
    else:
        cmd=[exe] if app=='unicode' else [exe,'service','direct','early','1','1','0','bad']
        p=sp.run(cmd,cwd=W,env=ENV,input=b'',capture_output=True)
        marker=(b'Must provide' if mode=='clean' else b'Expected an output') if app=='unicode' else (
            b'"count"' if mode=='clean' else b'invalid repetition count')
        assert p.returncode and marker in p.stderr,p.stderr
    return p.returncode

def check(app,profiles,tag):
    intact(app)
    if app=='rg':edge12.fixtures()
    out={}
    for mode in STATES:
        for ident,exe in variants_for(app,mode,profiles).items():
            v,p=ident.split('-')
            h=sha(exe)
            assert h==load(dest(app,v,p,mode))['sha']
            obs={k:invoke(app,exe,k,True) for k in cases(app)}
            obs['extra']=more(app,exe)
            if not out:truth=obs
            assert obs==truth,(exe,list(k for k in truth if truth[k]!=obs[k]))
            out[mode+'-'+ident]=dict(sha=h,check=digest(json.dumps(obs,sort_keys=True).encode()),
                diagnostic=diagnostic(app,exe,mode))
    save(D/(tag+'-'+app+'-check.json'),dict(truth=truth,binaries=out))
    print(time.strftime('%T'),app,len(out),'passed',flush=True)
if __name__=='__main__':
    for app in sys.argv[1:]:check(app,BASIC,'main')
