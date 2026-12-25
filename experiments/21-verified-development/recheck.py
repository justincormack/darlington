"""Replay every retained final source after development, outside the agent budgets."""
from grade import *
from inspect_run import ids

def repeat(k):
    r=readrun(k)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        setup(d,r['stage'])
        g=check(d,submitted(k),r['stage'],r['arm'])
    for f in ['sha','ok','axioms','edges']:
        assert g.get(f)==grades(k)[-1].get(f),(k,f)
    return dict(id=k,**g)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        rows=list(pool.map(repeat,ids()))
    gz(D/'rechecked.json.gz',rows)
    print(sum(r['ok'] for r in rows),'of',len(rows),'final contracts pass')
