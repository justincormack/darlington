"""Replay arithmetic, packet contents and joins without executing agent code."""
import tempfile
from score import *
from review import review
from drafts import recover
from placement import compare
from packets import fill,schedule

def audit():
    assert load(D/'plan.json')==schedule()
    assert {x['id'] for x in schedule()}==set(load(D/'threads.json'))
    assert len(set(load(D/'threads.json').values()))==32
    packets=load(D/'packets.json')
    meta=load(D/'checks.json')
    extra=load(D/'extra.json')
    passing=set()
    with tempfile.TemporaryDirectory() as p:
        out=Path(p)
        for t in jobs:
            prev={}
            for g in 'ABCD':
                folder=out/(t+'-'+g)
                fill(folder,t,g)
                m={str(f.relative_to(folder)):sha(f) for f in folder.rglob('*') if f.is_file()}
                assert prev.items()<=m.items() and m==packets[folder.name]
                prev=m
            for k in kinds(t):
                record=meta[t][k]
                assert record==load(D/'controls.json')[t][k]
                assert record['source']==hashlib.sha256(baseline(t,k).encode()).hexdigest()
            ks={r['id'] for r in schedule() if r['task']==t}
            assert set(meta[t])==ks.union(kinds(t))
            for k in ks:
                if meta[t][k]['ok']:
                    passing.add(k)
                    assert meta[t][k]['checks']==meta[t][targets[t]]['checks']
        assert set(extra)==passing
        for x,d in sessions():
            assert x['timeout'] or (x['usage'] and x['exit']==0)
            assert all(0<dt<=x['elapsed'] for dt,_ in x['edits'])
            assert x['edits']==sorted(x['edits'])
            if not x['edits']:assert sha(d/'update.rs')==sha(E/'common/update.rs')
        histories={x['id']:x for x,_ in sessions()}
        rows=load(D/'drafts.json')
        assert len(rows)==sum(max(0,len(x['edits'])-1) for x in histories.values())
        for row in rows:
            x=histories[row['id']]
            dt,h=x['edits'][row['index']]
            assert row['time']==dt and h in recover(x)
            if row['meta']['ok']:
                assert row['meta']['source']==h and len(row['observations'])==20
                assert row['meta']['checks']==meta[x['task']][targets[x['task']]]['checks']
                for block in row['observations']:
                    assert min(block['draft'],block['final'])>0
                    assert block['digest']==next(r['hash'] for r in load(D/'times.json')
                        if r['task']==x['task'] and r['geometry']==block['geometry'])
        assert len(list(compare()))==8
        score(out)
        review(out)
        for f in out.glob('*.csv'):
            assert f.read_bytes()==(D/f.name).read_bytes(),f.name
    print('16 nested packets, 32 unique threads,',len(passing),'accepted,',
          sum(v['ok'] for v in extra.values()),'supplemental passes, 80 measurement blocks verified')
if __name__=='__main__':audit()
