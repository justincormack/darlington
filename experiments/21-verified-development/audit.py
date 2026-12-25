"""Recompute archival checks without executing the recorded submissions."""
from lineage import *
from inspect_run import ids
from performance import targets
from design import ticket_for
from strategies import strategy_rows
from fingerprints import comparison,selected
from summary import summarize

def packets():
    plan=load(D/'freeze.json')
    assert plan['waves']==schedule()
    for f,h in plan['identity'].items():assert sha((E/f).read_bytes())==h,f
    checks=load(D/'validation.json')
    assert all(checks[s]['ok'] for s in stages if s!='both')
    assert not any(checks[k]['ok'] for k in ['weak','stale','badmask','gap','unapproved'])
    assert checks['trace']['ok']
    assert len(set(ids()))==128
    threads=set()
    stamps=[]
    end=0
    for wave in plan['waves']:
        for j in wave:
            k=j['id']
            x=readrun(k)
            assert all(x[f]==v for f,v in j.items()) and not x['changed'],k
            assert x['thread'] and x['thread'] not in threads
            threads.add(x['thread'])
            assert x['timeout'] or (x['status']==0 and x['usage'])
            assert x['launch']>=end
            stamps.extend([(x['launch'],1),(x['launch']+round(x['elapsed']*1e9),-1)])
            with tempfile.TemporaryDirectory() as tmp:
                d=Path(tmp)
                msg=ticket_for(d,j)
                (d/'Spec.lean').write_text(spec(j['stage']))
                shutil.copy(toolchain,d)
                if j['parent']:
                    src=submitted(j['parent'])
                    (d/'Solution.lean').write_text(src)
                    assert x['drafts'][0]==[0,src]
                assert files(d)=={a:h for a,h in x['initial'].items() if a!='Spec.olean'},k
                assert x['prompt']=='\n'.join([(E/'prompt.txt').read_text().format(budget=j['budget']),load(E/'arms.json')[j['arm']],msg])
        end=max(t for t,v in stamps)
    live=0
    for tick,delta in sorted(stamps):
        live+=delta
        assert 0<=live<=plan['parallel']
    return threads
def check_results(local=False):
    threads=packets()
    for k in ids()+[a+s for s in ['stack','batch'] for a in 'ABCD']:
        r=readrun(k)
        if k not in ids():
            assert r['thread'] not in threads
            threads.add(r['thread'])
        prev=-1
        for i,((ts,body),g) in enumerate(zip(r['drafts'],grades(k),strict=True),1):
            assert g['sha']==sha(body) and g['time']==ts and prev<ts<=min(r['elapsed'],r['budget']),k
            prev=ts
            if not g['ok']:continue
            for line in g['axioms']:
                assert set(line.split('#[')[1].rstrip(']').split(', '))<={'','Classical.choice','propext','Quot.sound'},k
            assert any(s.startswith('AX answer ') for s in g['axioms'])
            if not k[0].isdigit():continue
            b=load(runpath(k)/f'build{i}.json')
            assert b['files']['Solution.lean']==g['sha']
            assert b['files']['Spec.lean']==r['initial']['Spec.lean']
            if k[2:] in ['mask','port']:
                if 'retry' in b:assert 'error' in b['dispatch']
                counts=dispatch_result(b)['counts']
                assert sorted(map(int,counts))==[0,1,2,3,4,7,8,9,15,16,17,31,32,33]
                assert dispatch_result(b)['ok']==all((v>0)==(int(c) in {1,2,4,8,16,32}) for c,v in counts.items())
            if local:
                assert b['files']['bench']==sha((W/'native'/f'{k}-{i}'/'bench').read_bytes())
    proofs=unpack(D/'rechecked.json.gz')
    assert [p['id'] for p in proofs]==ids()
    for g in proofs:
        assert all(g.get(f)==grades(g['id'])[-1].get(f) for f in ['sha','ok','axioms','edges'])
    assert set(unpack(D/'terms.json.gz'))=={f'{k}-{n}' for k,n in selected(ids())}
    for stage in stages:
        b=load(D/'controls'/(stage+'.json'))
        assert b['files']['Solution.lean']==sha(reference(stage))
        assert b['files']['Spec.lean']==sha(spec(stage))
        if local:assert b['files']['bench']==sha((W/'native'/stage/'bench').read_bytes())
    from allocation import jobs
    probes=list(csv.DictReader((D/'allocation.csv').open()))
    expected={key:s for key,s,_ in jobs(ids())}
    assert sorted(p['draft'] for p in probes)==sorted(expected)
    for p in probes:
        s=expected[p['draft']]
        assert int(p['text'])>0 and int(p['writes'])>0 and int(p['copies'])<=int(p['writes'])
    return len(threads)
def check_times():
    timed={f'{k}-{n}':readrun(k)['stage'] for k in ids() for n,_ in targets(k)}
    rows=unpack(D/'times.json.gz')
    assert len(rows)==8*len(timed)
    for j in range(8):
        subset=[r for r in rows if r['rep']==j]
        assert sorted(r['id'] for r in subset)==sorted(timed)
        sums={}
        for r in subset:
            assert timed[r['id']]==r['ref']
            assert sorted(r['order'])==sorted(r['ns'])==sorted([r['id'],r['ref']])
            assert all(len(t)==4 and min(t)>0 for t in r['ns'].values())
            # All implementations of the same policy receive the same oracle.
            policy='drain' if r['ref']=='drain' else 'policy' if r['ref'] in ['policy','merge','both','port'] else 'flat'
            if policy not in sums:sums[policy]=oracle(policy,7821+j,512,128)
            assert r['sums']==sums[policy]
    from placement import pairs,symbols
    layouts=unpack(D/'placement.json.gz')
    assert set(layouts['meta'])==set(symbols)
    for k,entries in layouts['meta'].items():
        assert len({e['address']%64 for e in entries})==4
        assert len({e['size'] for e in entries})==1
        assert all(e['symbol']==symbols[k] for e in entries)
    expected=[(s,k,p,j) for s,k in pairs for p in [0,16,32,48] for j in range(8)]
    assert sorted((r['ref'],r['id'],r['pad'],r['rep']) for r in layouts['rows'])==sorted(expected)
    for r in layouts['rows']:
        assert set(r['ns'])=={r['ref'],r['id']}
        assert all(len(v)==4 and min(v)>0 for v in r['ns'].values())
    return len(timed)
if __name__=='__main__':
    n=check_results('--local' in sys.argv)
    print(n,'distinct sessions and all packets checked')
    if '--before-timing' not in sys.argv:
        print(check_times(),'native drafts checked against the oracle')
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            score(out)
            lineage(out)
            comparison(out)
            summarize(out)
            table(out/'strategies.csv',strategy_rows([k for s in stages for k in sorted(labels(s))]))
            for p in out.glob('*.csv'):assert p.read_bytes()==(D/p.name).read_bytes(),p
        print('All gate, effort and dependency tables reproduced')
