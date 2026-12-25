"""Rebuild successful submissions, repeat proofs, capture exact outputs and meter every call."""
from launch24 import *
from exact import RESERVE,exact
import examples
from workers import identify
from probe import instrument

M=read(DATA/'manifest.json')
JOBS={j['key']:j for wave in M['waves'] for j in wave}
CONTROLS={t+str(i):t for t in TASKS for i in range(4)}
OUT=WORK/'replay'
PADS=[0,16,32,48]
REF={'compact':'compact3','runs':'runs0'}
@functools.cache
def trial(k):return read(path(JOBS[k]))
def task(k):return CONTROLS[k] if k in CONTROLS else JOBS[k]['task']
def entries(k):
    if k in CONTROLS:
        src=getattr(examples,task(k))(int(k[-1]))
        yield 0,dict(src=src,sha=sha(src),proof=True)
    else:
        for i,a in enumerate(trial(k)['attempts'],1):
            if a['ok']:yield i,a
def file(k):return DATA/'replay'/(k+'.json.gz')
@functools.cache
def meta(k):return read(file(k))

def setup(t):
    d=OUT/t
    d.mkdir(parents=True,exist_ok=True)
    (d/'Spec.lean').write_text(spec(t))
    run(d,'lean','-j1','-o','Spec.olean','-c','Spec.c','Spec.lean')
    run(d,'leanc','-O3','-c','Spec.c','-o','Spec.o')
    for p in PADS:
        (d/'pad.c').write_text(f'__asm__(".text\\n.balign 16\\n.global layout_pad\\nlayout_pad:\\n.fill {p},1,0x90");\n')
        run(d,'leanc','-O3','-c','pad.c','-o',f'{p}.o')
    for seed in RESERVE:
        expected(t,'reserve',seed)
        exact(t,seed)

def binname(pad):return 'bench'+(str(pad) if pad else '')

def link(k,name,pad):
    d=OUT/name
    b=OUT/task(k)
    f=binname(pad)
    run(d,'leanc','-O3',str(b/f'{pad}.o'),'-Wl,-u,layout_pad',str(b/'Spec.o'),'Solution.o','Main.o','-o',f)
    hs={'bench':sha((d/f).read_bytes()),'Solution.c':sha((d/'Solution.c').read_bytes())}
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        for src,dst in [(f,'bench'),('Solution.c','Solution.c')]:os.link(d/src,Path(tmp)/dst)
        w=identify(Path(tmp),hs)
    text=int(run(d,'size',f).stdout.splitlines()[1].split()[0])
    helpers={p[3]:[int(p[0],16),int(p[1],16)] for l in run(d,'nm','-S','--defined-only',f).stdout.splitlines()
             if len(p:=l.split())==4 and p[3] in ['l_store___redArg','l_chunk','l_finish','l_Array_shrink___redArg']}
    check(run(d,'./'+f,'0'),task(k),'reserve',0)
    return dict(sha=hs['bench'],text=text,helpers=helpers,**w)

def build_one(k,i,a):
    s=time.monotonic()
    t=task(k)
    base=OUT/t
    name=k if not i else f'{k}-{i}'
    d=OUT/name
    d.mkdir(exist_ok=True)
    shutil.copyfile(base/'Spec.olean',d/'Spec.olean')
    assert sha(a['src'])==a['sha']
    (d/'Solution.lean').write_text(a['src'])
    run(d,'lean','-j1','-o','Solution.olean','-c','Solution.c','Solution.lean')
    sol=(d/'Solution.c').read_text()
    if i:
        assert sha(sol)==a['files']['Solution.c'] and sha((base/'Spec.c').read_bytes())==a['files']['Spec.c']
    ax=None
    if 'proof' in a:
        (d/'Check.lean').write_text(CHECK)
        log=run(d,'lean','-j1','Check.lean').stdout
        assert log.endswith('ACCEPT\n')
        ax=[l for l in log.splitlines() if l.startswith('AX ')]
        if i:assert ax==a['ax']
    (d/'Main.lean').write_text(main(t,'reserve'))
    run(d,'lean','-j1','-c','Main.c','Main.lean')
    m=(d/'Main.c').read_text()
    assert re.search(r'= lean_io_mono_nanos_now\(\);\s*\w+ = l_target(?:___redArg)?\(.*?\);[^{}]*?= lean_io_mono_nanos_now\(\);',m),name
    for f in ['Solution','Main']:run(d,'leanc','-O3','-c',f+'.c','-o',f+'.o')
    binary=link(k,name,0)
    body=meter.driver(m,t)
    body,n=re.subn(r'(\w+) = l_target(?:___redArg)?\([^;]*;\nend_meter\([^;]*;',lambda m:m[0]+f'\ncapture({m[1]});',body)
    assert n==1
    (d/'Driver.c').write_text('extern void capture(void *);\n'+body)
    run(d,'leanc','-O3','-D'+t.upper(),str(base/'Spec.o'),'Solution.o','Driver.c',str(ROOT/'CheckOutput.c'),
        str(ROOT/'Meter.c'),*meter.WRAP,'-o','probe')
    diag=[]
    for seed in RESERVE:
        p=run(d,'./probe',str(seed))
        check(p,t,'reserve',seed)
        data=(d/'exact.bin').read_bytes()
        assert data==exact(t,seed),(name,seed)
        rows=meter.counters(p.stderr)
        dims=expected(t,'reserve',seed)[1]
        assert [r['live'] for r in rows]==[v for n,v in dims]
        flags=meter.flags(t,rows,[n for n,v in dims])
        diag.append(dict(seed=seed,exact=sha(data),flags=flags,rows=rows))
    (d/'exact.bin').unlink()
    calls=sorted(set(re.findall(r'= ((?:l_|lean_array_|lean_copy_)\w+)\(',sol)))
    return dict(id=name,key=k,i=i,source=a['sha'],ax=ax,solution=sha(sol),driver=sha(m),calls=calls,
                build=binary,probe=sha((d/'probe').read_bytes()),diag=diag,seconds=time.monotonic()-s)

def choices(k):
    r=trial(k)
    rows={b['i']:b for b in meta(k)}
    for cut in STEPS:
        done=[(i,a) for i,a in entries(k) if a['end']<=cut]
        for gate in ['V','T','free']:
            ok=[(i,a) for i,a in done if (gate=='T' or 'proof' in a) and (gate=='free' or not a['blocked'])]
            i,a=min(ok,key=lambda x:(x[1]['score'],x[1]['end']),default=(0,{}))
            yield dict(key=k,cut=cut,gate=gate,nominee=rows[i]['id'] if i else '',ready=a.get('end'),
                       attempts=sum(x['end']<=cut for x in r['attempts']),measured=len(done),
                       workers=len({rows[j]['build']['worker'] for j,v in done}),training=a.get('score'))

def wanted(k):
    if k in CONTROLS:return {k}
    return {n['nominee'] for n in choices(k) if n['nominee']}|{f'{k}-{i}' for i,a in entries(k) if a['blocked'] and 'proof' in a}

def place(b):
    bs=[b['build']]+[link(b['key'],b['id'],p) for p in PADS[1:]]
    sym=max(bs[0]['symbols'],key=lambda n:bs[0]['symbols'][n]['size'])
    offsets=[v['symbols'][sym]['start']%64 for v in bs]
    complete=len(set(offsets))==4 and len({v['symbols'][sym]['size'] for v in bs})==1
    return dict(symbol=sym,builds=bs,offsets=offsets,complete=complete)

def rebuild(keys,jobs):
    for t in TASKS:setup(t)
    with cf.ThreadPoolExecutor(jobs) as pool:
        groups={k:[pool.submit(build_one,k,i,a) for i,a in entries(k)] for k in keys if not file(k).exists()}
        for k,fs in groups.items():
            rows=[f.result() for f in fs]
            write(file(k),rows)
            print(time.strftime('%T'),k,len(rows),flush=True)
        jobs={b['id']:pool.submit(place,b) for k in keys for b in meta(k)
              if b['id'] in wanted(k) and not pfile(b['id']).exists()}
        for name,f in jobs.items():
            v=f.result()
            if not v['complete']:print('incomplete',name)
            write(pfile(name),v)
def pfile(name):return DATA/'placements'/(name+'.json.gz')

if __name__=='__main__':
    selection=sys.argv[1:] or ['controls','1','2','3']
    keys=[k for k in CONTROLS if 'controls' in selection]+[k for k in JOBS if k[0] in selection]
    rebuild(keys,len(os.sched_getaffinity(0)) if len(os.sched_getaffinity(0))<8 else 7)
