"""Release a single first-parent transition, then wait for both maintenance decisions."""
from check import *
import datetime
def now():return datetime.datetime.now(datetime.UTC).isoformat()
def file(i):return D/'steps'/f'{i:02}.json'
def response(a,i):return E/'maintainers'/a/f'{i:02}'
def selected(a,i):
    if a=='A':return None
    if a=='stale':return E/'patches/skip.patch'
    for j in range(i,-1,-1):
        r=response(a,j)
        if (r/'fallback').exists():return None
        if (r/'edit.patch').exists():return r/'edit.patch'
    return E/'patches/skip.patch'
def current(a,i):
    for j in range(i,-1,-1):
        p=response(a,j)/'policy.py'
        if p.exists():return p
    return E/'maintainers'/a/'policy.py'
def install(root,a,i):
    patch=selected(a,i)
    if patch:shutil.copy(patch,root/'skip.patch')
    for j in range(-1,i+1):
        source=E/'maintainers'/a if j<0 else response(a,j)
        for name in ('evidence.json','record.py'):
            if (source/name).exists():shutil.copy(source/name,root/name)
def propose(i,a,src,info,delta):
    root=W/a
    ship=root/'ship'
    sync(src,root/'upstream')
    dump(root/'input.json',info)
    (root/'delta.patch').write_bytes(delta)
    start=time.monotonic()
    if a=='B' and i:
        replay.direct(root,src,i)
    else:
        sync(src,ship)
        edit=selected(a,i-1)
        if edit:apply(ship,[edit])
        if a=='C':assert files(root/'upstream')==files(src)
    merge=time.monotonic()-start
    proposed=identity(files(ship))
    install(root,a,i-1)
    policy=current(a,i-1)
    shutil.copy(policy,root/'policy.py')
    t=time.monotonic()
    decision=json.loads(run(sys.executable,'policy.py',cwd=root))
    check=time.monotonic()-t
    return dict(merged=proposed,merge=round(merge,6),check=round(check,6),
                policy=sha(policy),decision=decision)
def resolve(i,a,row,src):
    root=W/a
    ship=root/'ship'
    assert identity(files(ship))==row['merged']
    r=response(a,i)
    if (r/'decision.txt').exists():
        install(root,a,i)
        row['review']=sha(r/'decision.txt')
        if (r/'edit.patch').exists() or (r/'fallback').exists():
            start=time.monotonic()
            sync(src,ship)
            edit=selected(a,i)
            if edit:apply(ship,[edit])
            row['repair']=round(time.monotonic()-start,6)
        if (r/'policy.py').exists() or (r/'evidence.json').exists():
            shutil.copy(current(a,i),root/'policy.py')
            t=time.monotonic()
            row['recheck']=json.loads(run(sys.executable,'policy.py',cwd=root))
            row['check']+=round(time.monotonic()-t,6)
            assert not row['recheck']['review']
            row['updated']=sha(current(a,i))
    row['proposal']=identity(files(ship))
    edit=selected(a,i)
    row['edit']=sha(edit) if edit else None
def verify(src,name,i):
    wall=time.monotonic()
    report=gate(src,name,i)
    exe=W/('tests-'+name)/'debug/rg'
    report['edges']=fixtures.fixture(exe)
    report['witness']=witness(exe)
    report['wall']=round(time.monotonic()-wall,5)
    return report
def advance(i,h,prev):
    src=W/'A'
    export(h,src)
    delta=git('diff','--binary',prev,h) if i else b''
    if i:assert git('rev-parse',h+'^1').decode().strip()==prev
    paths=git('diff','--name-only',prev,h).decode().splitlines() if i else []
    info=dict(step=i,paths=paths,message=git('show','-s','--format=%B',h).decode())
    arms='BC' if i%2==0 else 'CB'
    cache=W/f'pending-{i:02}.json'
    if not cache.exists():
        fetch(src)
        row=dict(step=i,rev=h,prev=prev,order=arms,paths=paths,delta=digest(delta),lock=sha(src/'Cargo.lock'),
            input=digest(json.dumps(info,sort_keys=True).encode()),opened=now(),A=dict(proposal=identity(files(src))))
        for a in arms:row[a]=propose(i,a,src,info,delta)
        row['predicted']=now()
        dump(cache,row)
    row=load(cache)
    needs=[a for a in arms if row[a]['decision']['review'] and not (response(a,i)/'decision.txt').exists()]
    if needs:
        print('REVIEW',i,{a:row[a]['decision'] for a in needs},flush=True)
        sys.exit(2)
    for a in arms:resolve(i,a,row[a],src)
    stale=W/'stale'
    sync(src,stale)
    apply(stale,[selected('stale',i)])
    row['stale']=dict(proposal=identity(files(stale)))
    row['decided']=now()
    tests={}
    for a in ['A','stale',*arms]:
        key=row[a]['proposal']
        if key not in tests:
            tree=src if a=='A' else (stale if a=='stale' else W/a/'ship')
            tests[key]=verify(tree,a,i)
        g=tests[key]
        row[a]['valid']=all(g[k]==tests[row['A']['proposal']][k] for k in ['edges','witness'])
        if a!='stale' and not row[a]['valid']:
            dump(W/f'failure-{i:02}-{a}.json',g)
            raise ValueError((i,a,'public gate'))
    row['tests']=tests
    row['sealed']=now()
    for a in arms:
        dump(W/a/'records'/f'{i:02}.json',dict(info=info,decision=row[a]))
    sync(src,W/'B/prior')
    sync(W/'B/ship',W/'B/last')
    dump(file(i),row)
    print('sealed',i,h[:9],len(tests),'stale',row['stale']['valid'],row['sealed'],flush=True)
if __name__=='__main__':
    seq=manifest()
    for i,h in enumerate(seq):
        if not file(i).exists():advance(i,h,seq[i-1] if i else None)
        else:assert load(file(i))['rev']==h
