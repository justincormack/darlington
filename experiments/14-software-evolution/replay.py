"""Chronological feeder. Manuscripts, other arm, reserve and future commits stay out of agent inputs."""
from common import *
from fixtures import fixture
import re,resource
H=W/'history'
def git(*args):return run('git','--git-dir',H,*args)
def order():
    f=W/'order'
    assert sha(f)==(D/'history.sha').read_text().split()[0]
    return f.read_text().splitlines()
def export(h,root):
    if root.exists():shutil.rmtree(root)
    root.mkdir(parents=True)
    run('tar','xf','-',cwd=root,input=git('archive',h))
def files(root):
    return {str(p.relative_to(root)):(('L'+os.readlink(p)) if p.is_symlink() else
           str(p.stat().st_mode&0o111)+sha(p)) for p in root.rglob('*') if p.is_symlink() or p.is_file()}
def identity(f):return digest(json.dumps(f,sort_keys=True).encode())
def sync(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    old,new=files(dest),files(src)
    for k in old.keys()-new.keys():(dest/k).unlink()
    for k,v in new.items():
        if old.get(k)!=v:
            p=dest/k
            p.parent.mkdir(exist_ok=True,parents=True)
            p.unlink(missing_ok=True)
            shutil.copy(src/k,p,follow_symlinks=False)
    assert files(dest)==new
def fetch(src):
    # Feeder only. No future lockfiles.
    if not (W/'deps'/sha(src/'Cargo.lock')).exists():
        env=ENV.copy()
        del env['CARGO_NET_OFFLINE']
        sp.run(['cargo','fetch','--locked','--target','x86_64-unknown-linux-gnu'],env=env,cwd=src,check=True)
        (W/'deps').mkdir(exist_ok=True)
        (W/'deps'/sha(src/'Cargo.lock')).touch()
def gate(src,arm,i):
    # One gate per distinct delivered tree per step. Keep builds out of measured caches.
    dest=W/('gate-'+arm)
    sync(src,dest)
    target=W/('tests-'+arm)
    t=time.monotonic()
    args=['cargo','test','--workspace','--exclude','grep-pcre2','--lib','--tests',
          '--locked','--offline','-j8','--target-dir',target]
    p=sp.run(args,cwd=dest,env=ENV,stdout=sp.PIPE,stderr=sp.STDOUT)
    out=p.stdout.decode(errors='replace')
    (W/f'gate-{arm}.log').write_text(out)
    counts=re.findall(r'test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored',out)
    assert not p.returncode and counts,(arm,i,out[-1400:])
    exe=target/'debug/rg'
    cases=fixture(exe)
    return dict(counts=list(map(lambda xs:sum(map(int,xs)),zip(*counts))),fixtures=digest(json.dumps(cases).encode()),
                binary=sha(exe),seconds=round(time.monotonic()-t,5))
def apply(src,patches):
    run('git','apply',*patches,cwd=src)
def direct(root,src,i):
    # Integrate once, then merge from previous base, ours and incoming.
    ship=root/'ship'
    if i==0:
        sync(src,ship)
        apply(ship,sorted((root/'edits').glob('*.patch')))
    else:
        prev=root/'prior'
        local=root/'last'
        sync(src,ship)
        old=files(prev)
        for k,h in files(local).items():
            if old.get(k)==h:continue
            if sha(prev/k)==sha(src/k):shutil.copy(local/k,ship/k)
            else:
                merged=run('git','merge-file','-p',local/k,prev/k,src/k,cwd=root)
                (ship/k).write_bytes(merged)
def decide(arm,src,info,delta,ref):
    root=W/arm
    i=info['step']
    ship=root/'ship'
    dump(root/'input.json',info)
    (root/'delta.patch').write_bytes(delta)
    sync(src,root/'upstream')
    before=time.monotonic()
    if arm=='B':direct(root,src,i)
    else:
        sync(src,ship)
        apply(ship,sorted((root/'edits').glob('*.patch')))
        assert files(root/'upstream')==ref
    applied=time.monotonic()
    options=sorted((E/'maintainers'/arm).glob('[0-9][0-9].py'))
    previous=[p for p in options if int(p.stem)<i]
    shutil.copy(previous[-1] if previous else E/'maintainers'/arm/'policy.py',root/'policy.py')
    decision=json.loads(run(sys.executable,'policy.py',cwd=root))
    t=time.monotonic()
    row=dict(proposal=identity(files(ship)),decision=decision,policy=sha(root/'policy.py'),
             merge=round(applied-before,6),check=round(t-applied,6))
    if decision['review']:
        f=D/'reviews'/f'{i:02}-{arm}.txt'
        if not f.exists():
            print('Review',i,arm,decision,flush=True)
            sys.exit(2)
        row['review']=sha(f)
        newer=E/'maintainers'/arm/f'{i:02}.py'
        if newer.exists():
            start=time.monotonic()
            shutil.copy(newer,root/'policy.py')
            row['updated']=sha(newer)
            row['recheck']=json.loads(run(sys.executable,'policy.py',cwd=root))
            assert not row['recheck']['review']
            row['check']+=round(time.monotonic()-start,6)
    return row
def step(i,seq):
    h=seq[i]
    src=W/'A'
    export(h,src)
    ref=files(src)
    prev=seq[i-1] if i else None
    if i:assert git('rev-parse',h+'^1').decode().strip()==prev
    delta=git('diff','--binary',prev,h) if i else b''
    paths=git('diff','--name-only',prev,h).decode().splitlines() if i else []
    info=dict(step=i,paths=paths,message=git('show','-s','--format=%B',h).decode())
    row=dict(step=i,rev=h,parent=prev,paths=paths,delta=digest(delta),input=digest(json.dumps(info,sort_keys=True).encode()),
             lock=sha(src/'Cargo.lock'),A=dict(proposal=identity(ref)))
    fetch(src)
    row['A']['gate']=gate(src,'A',i)
    row['order']='BC' if i%2==0 else 'CB'
    tested={row['A']['proposal']:'A'}
    for a in row['order']:
        row[a]=decide(a,src,info,delta,ref)
        ship=W/a/'ship'
        key=row[a]['proposal']
        if key in tested:
            row[a]['gate']=row[tested[key]]['gate']
            row[a]['shared']=tested[key]
        else:
            row[a]['gate']=gate(ship,'edit',i)
            tested[key]=a
        assert row[a]['gate']['fixtures']==row['A']['gate']['fixtures']
        for name in ['pool','exclude']:assert row[a]['decision'][name]
    for a in 'BC':
        root=W/a
        dump(root/'records'/f'{i:02}.json',dict(info=info,record={k:v for k,v in row[a].items() if k!='shared'}))
    sync(src,W/'B/prior')
    sync(W/'B/ship',W/'B/last')
    dump(D/'steps'/f'{i:02}.json',row)
    print('sealed',i,h[:9],row['A']['gate']['counts'],len(paths),time.strftime('%T'),flush=True)
if __name__=='__main__':
    seq=order()
    for i in range(len(seq)):
        f=D/'steps'/f'{i:02}.json'
        if not f.exists():step(i,seq)
        else:assert load(f)['rev']==seq[i]
