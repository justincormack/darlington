"""Offline consistency checks. No Lean execution or CLI inference."""
from score import *
from prepare import schedule, statements
from reading import reading
from reuse import reuse

def audit():
    plan=read(D/'freeze.json')
    assert plan['blocks']==schedule()
    for name,h in plan['files'].items():assert digest((E/name).read_bytes())==h,name
    for t in tasks:
        assert (E/t/'Claims.txt').read_text()=='\n\n'.join(statements(t))+'\n'
        checks=read(D/(t+'-checks.json'))
        assert checks['control']['ok'] and not checks['goal']['ok']
        assert all(not checks[n]['ok'] for n in ['gap','axiom','weaker','altered'])
        for arm in 'ABCD':
            m=plan['packets'][t+arm]
            assert set(m)=={'lean-toolchain'}|{n+ext for n in modules(arm) for ext in ('.lean','.olean')}|({'Claims.txt'} if arm in 'CD' else set())
            for name,h in m.items():
                if name.endswith('.olean'):continue
                p=E.parents[1]/name if name=='lean-toolchain' else E/t/name
                assert digest(p.read_bytes())==h
            if arm!='A':assert before.items()<=m.items()
            before=m
        run=read(D/'benchmark.json')[t]
        assert len(run['rounds'])==10 and run['cases']>0
        for q in run['rounds']:
            assert sorted(q['order'])==['fast','ref'] and min(q['ns'].values())>0
    threads=set()
    def session(k):
        r,x=observations(k)
        assert r['thread'] and r['thread'] not in threads
        threads.add(r['thread'])
        assert not r['changed'] and (r['timeout'] or (r['status']==0 and r['usage']))
        gs=grades(k)
        assert len(gs)==len(r['snapshots'])
        prev=0
        for (ts,h),g in zip(r['snapshots'],gs):
            assert prev<=ts<=min(r['elapsed'],r['budget'])
            prev=ts
            if g['ok']:
                assert g['axioms'].startswith('AXIOMS #[')
                ax=g['axioms'].split('[')[1].rstrip(']').split(', ')
                assert set(ax)<={'','propext','Classical.choice','Quot.sound'}
                assert ['answer','type','Goal','Task'] in g['edges']
                assert g['costs']['check']>0
        return r
    for i in range(1,7):session(f'p{i}')
    end=0
    for block in plan['blocks']:
        marks=[]
        for job in block:
            r=session(job['id'])
            assert all(r[k]==v for k,v in job.items())
            assert r['initial']==plan['packets'][r['task']+r['arm']]
            assert r['launch']>=end
            marks.extend([(r['launch'],1),(r['launch']+int(r['elapsed']*1e9),-1)])
        live=0
        for end,change in sorted(marks):
            live+=change
            assert live<=plan['parallel']
    with tempfile.TemporaryDirectory() as tmp:
        score(Path(tmp))
        reuse(Path(tmp))
        table(Path(tmp)/'displayed.csv',reading())
        for path in Path(tmp).glob('*.csv'):assert path.read_bytes()==(D/path.name).read_bytes(),path
    print(len(threads),'distinct threads, four balanced blocks, packet identities, grades and tables checked')
if __name__=='__main__':audit()
