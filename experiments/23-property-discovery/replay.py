"""Independent native replay of observed submissions. See reproduce.md before use."""
from tasks import *
from records23 import JOBS,PLAN,completed,label,screen,trial,pick,publish
from rules import violations
import re,sys,shutil
sys.path.append(str(PREV))
from workers import identify

OUT=WORK/'reserve'
META=DATA/'replay'
PADS=(0,16,32,48)

def setup(t):
    d=OUT/t
    d.mkdir(exist_ok=True,parents=True)
    (d/'Spec.lean').write_text(source(t,'Spec'))
    run(d,'lean','-j1','-o','Spec.olean','-c','Spec.c','Spec.lean')
    run(d,'leanc','-O3','-c','Spec.c','-o','Spec.o')
    for pad in PADS:
        (d/'pad.c').write_text(f'__asm__(".text\\n.balign 16\\n.global layout_pad\\nlayout_pad:\\n.fill {pad},1,0x90");\n')
        run(d,'leanc','-O3','-c','pad.c','-o',f'{pad}.o')

def binname(pad):return 'bench'+(str(pad) if pad else '')

def link(name,t,pad):
    d=OUT/name
    base=OUT/t
    f=binname(pad)
    inputs=[str(base/'Spec.o'),str(base/f'{pad}.o')]
    if t=='runs' and pad:inputs.reverse()
    run(d,'leanc','-O3',*inputs,'-Wl,-u,layout_pad','Solution.o','Main.o','-o',f)
    hs={'bench':sha((d/f).read_bytes()),'Solution.c':sha((d/'Solution.c').read_bytes())}
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        for src,dst in [(f,'bench'),('Solution.c','Solution.c')]:os.link(d/src,Path(tmp)/dst)
        w=identify(Path(tmp),hs)
    text=int(run(d,'size',f).stdout.splitlines()[1].split()[0])
    return dict(sha=hs['bench'],text=text,**w)

def diagnostics(t,p):
    values=counters(p.stderr)
    seed=SEEDS['reserve'][0]
    check_output(p,PLAN['sums'][t]['reserve'][str(seed)])
    groups=[]
    for i in range(8):
        batch=[(v,n) for v,(c,s,n) in zip(values,lengths('reserve',seed),strict=True) if c==i]
        tag=[violations(v,n,v['live'] if t=='runs' else 0) for v,n in batch]
        groups.append(dict(**{f:sum(v[f] for v,n in batch) for f in values[0]},
                           failures=sum(bool(x) for x in tag),flags=sorted({f for fs in tag for f in fs})))
    return groups

def build_one(k,i,a):
    start=time.monotonic()
    key=label(k,i)
    t=k if k in TASKS else JOBS[k]['task']
    base=OUT/t
    d=OUT/key
    d.mkdir(exist_ok=True,parents=True)
    for f in ['Spec.olean','Spec.c']:shutil.copyfile(base/f,d/f)
    assert sha(a['src'])==a['sha']
    (d/'Solution.lean').write_text(a['src'])
    run(d,'lean','-j1','-o','Solution.olean','-c','Solution.c','Solution.lean')
    src=(d/'Solution.c').read_text()
    if 'files' in a:
        assert sha(src)==a['files']['Solution.c'] and sha((d/'Spec.c').read_bytes())==a['files']['Spec.c']
    ax=None
    if 'proof' in a:
        (d/'Check.lean').write_text(CHECK)
        p=run(d,'lean','-j1','Check.lean')
        assert p.stdout.endswith('ACCEPT\n')
        ax=[s for s in p.stdout.splitlines() if s.startswith('AX')]
        if 'ax' in a:assert a['ax']==ax
    (d/'Main.lean').write_text(harness(t,'reserve'))
    run(d,'lean','-j1','-c','Main.c','Main.lean')
    m=(d/'Main.c').read_text()
    assert re.search(r'= lean_io_mono_nanos_now\(\);\s*\w+ = l_target\(.*?\);[^{}]*?= lean_io_mono_nanos_now\(\);',m),key
    for f in ['Solution','Main']:run(d,'leanc','-O3','-c',f+'.c','-o',f+'.o')
    b=link(key,t,0)
    sensor,driver=instrument(src,m,t)
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        q=Path(tmp)
        (q/'Sensor.c').write_text(sensor)
        (q/'Driver.c').write_text(driver)
        run(q,'leanc','-O3',str(base/'Spec.o'),'Sensor.c','Driver.c','-o','probe')
        diag=diagnostics(t,run(q,'./probe',str(SEEDS['reserve'][0])))
        probe=sha((q/'probe').read_bytes())
    check_output(run(d,'./bench','0'),PLAN['sums'][t]['reserve']['0'])
    return dict(id=key,task=t,i=i,source=a['sha'],ax=ax,c=sha(src),driver=sha(m),build=b,
                probe=probe,diag=diag,seconds=time.monotonic()-start)

def entries(k):
    if k in TASKS:
        src=source(k)
        return [(1,dict(src=src,sha=sha(src),proof=True))]
    assert not trial(k)['changed']
    return completed(k)

def filename(k):return META/(k+'.json.gz')
def meta(k):return read(filename(k))

def rebuild(keys,parallel):
    META.mkdir(exist_ok=True)
    for t in TASKS:setup(t)
    with cf.ThreadPoolExecutor(parallel) as pool:
        tasks={}
        for k in keys:
            if filename(k).exists():continue
            if k not in TASKS and screen(k):print('Review',k,screen(k),flush=True)
            tasks[k]=[pool.submit(build_one,k,i,a) for i,a in entries(k)]
        errors=[]
        for k,jobs in tasks.items():
            try:
                rows=[j.result() for j in jobs]
                write(filename(k),rows)
                print(time.strftime('%T'),k,len(rows),flush=True)
            except Exception as e:
                print('ERROR',k,str(e)[:400],flush=True)
                errors.append(k)
        if errors:raise RuntimeError(errors)

def choices(k,rows):
    pairs=completed(k)
    workers={r['i']:r['build']['worker'] for r in rows}
    cuts=[(str(s),s) for s in PLAN['steps']]
    seen=set()
    for i,a in pairs:
        w=workers[i]
        if w in seen:continue
        seen.add(w)
        if len(seen) in (2,5,10):cuts.append(('n'+str(len(seen)),a['end']))
    for point,stamp in cuts:
        done=[(i,a) for i,a in pairs if a['end']<=stamp]
        for gate in ('T','V','free'):
            i,a=pick(done,gate)
            yield dict(key=k,point=point,stamp=stamp,gate=gate,attempts=sum(x['end']<=stamp for x in trial(k)['attempts']),
                       tested=len(done),distinct=len({workers[j] for j,_ in done}),
                       candidate=label(k,i) if i else '',name=a.get('name'),ready=a.get('end'),
                       proof=int('proof' in a),score=a.get('score'))

def nominations():return [x for k in JOBS for x in choices(k,meta(k))]

def nominated(noms):
    names={x['candidate'] for x in noms if x['candidate']}
    names.update(label(t,1) for t in TASKS)
    names.update(label(k,i) for k in JOBS for i,a in completed(k) if a['blocked'] and 'proof' in a)
    return names

def place(r):
    name=r['id']
    bs=[r['build']]+[link(name,r['task'],p) for p in PADS[1:]]
    syms=bs[0]['symbols']
    sym=max(syms,key=lambda n:syms[n]['size'])
    positions=[b['symbols'][sym]['start']%64 for b in bs]
    ok=len(set(positions))==4 and len({b['symbols'][sym]['size'] for b in bs})==1
    for p in PADS[1:]:check_output(run(OUT/name,'./'+binname(p),'0'),PLAN['sums'][r['task']]['reserve']['0'])
    return name,dict(builds=bs,symbol=sym,positions=positions,complete=ok,padBeforeSpec=r['task']=='runs')

def placements():
    noms=nominations()
    publish('choices',noms,False)
    wanted=nominated(noms)
    rows=[r for k in [*TASKS,*JOBS] for r in meta(k) if r['id'] in wanted]
    with cf.ThreadPoolExecutor(8) as p:data=dict(p.map(place,rows))
    assert set(data)==wanted
    write(DATA/'placements.json.gz',data)
    print(len(data),'placements, incomplete',[k for k,v in data.items() if not v['complete']],flush=True)

if __name__=='__main__':
    if 'build' in sys.argv:rebuild([*TASKS,*JOBS],8)
    if 'place' in sys.argv:placements()
