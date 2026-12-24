"""One executable at one path. Rotate hard links to independently populated identical files."""
from cross import *
from account import table
def copies(other):
    expected=load(D/'inputs.json')['hold2/large']
    roots=[W/'hold2/large',other/'hold2/large']
    for n in range(6):
        name='copy'+str(n)
        assert tree(name,'large',expected['n'],expected['lines'],expected['seed'])==expected
        roots.append(W/name/'large')
    work=W/'aliases'
    work.mkdir(exist_ok=True)
    coords=[]
    for n,root in enumerate(roots):
        alias=work/str(n)
        alias.mkdir()
        for p in (root/'src').iterdir():os.link(p,alias/p.name)
        checks={p.name:sha(p) for p in alias.iterdir()}
        assert digest(json.dumps(checks,sort_keys=True).encode())==expected['hash']
        coords.append([p.stat().st_ino for p in sorted(alias.iterdir())])
    assert len(set(sum(coords,[])))==32
    rng=random.Random(16122)
    exe=binary(15,'R')
    trials=[]
    def select(n):
        os.rename(work/str(n),work/'src')
    def restore(n):
        os.rename(work/'src',work/str(n))
    for n in range(8):
        select(n)
        try:
            for m in ['auto','map']:search(exe,m,work)
        finally:restore(n)
    for j in range(15):
        t=sibling()
        ns=[]
        for n,m in rng.sample(list(itertools.product(range(8),['auto','map'])),16):
            select(n)
            try:ns.append([n,m,search(exe,m,work)])
            finally:restore(n)
        trials.append(dict(ns=ns,sibling=[x-y for x,y in zip(sibling(),t)]))
    dump(D/'copies.json',dict(sha=sha(exe),hash=expected['hash'],rounds=trials,inodes=coords))
def stats():
    data=load(D/'copies.json')
    assert data['sha']==load(record(15,'R'))['sha'] and data['hash']==load(D/'inputs.json')['hold2/large']['hash']
    assert len(set(sum(data['inodes'],[])))==32
    rows=[]
    for n in range(8):
        pairs=[{m:v for i,m,v in r['ns'] if i==n} for r in data['rounds']]
        q=sorted(r['map']/r['auto'] for r in pairs)
        assert len(q)==15
        rows.append([n,*[st.median(r[m] for r in pairs)/1e6 for m in ['auto','map']],q[1],q[7],q[13]])
    return rows
if __name__=='__main__':
    copies(Path(sys.argv[1]))
    table(D,'copies','copy R_ms F_ms second median fourteenth',stats())
