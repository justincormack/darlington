"""Check identities, proof coverage, checkpoint membership and summaries offline."""
import sys
import statistics as st
from launch import read
from inspect_study import ids,attempts
from tickets import *
from reserve import path_for, PADS, metadata
from choices import nominations, selected, put
from effort import summarize
from evaluate import packed, expensive, task_of, ORDER, label


def audit_inputs():
    plan=json.loads((DATA/'study.json').read_text())
    for f,h in plan['identity'].items():
        assert digest((ROOT/f).read_bytes())==h,f
    assert plan['waves']==schedule() and plan['checkpoints']==STEPS
    assert plan['train']==TRAIN and plan['reserve']==RESERVE
    assert {s//10000 for s in TRAIN}.isdisjoint({s//10000 for s in RESERVE})
    assert plan['sums']=={t:{kind:sums(t,kind) for kind in LENGTHS} for t in TASKS}
    assert plan['toolchain']==TOOLCHAIN and plan['lengths']=={k:list(v) for k,v in LENGTHS.items()}
    threads=set()
    finish=0
    for wave in plan['waves']:
        assert len({j['cpu'] for j in wave})==len(wave)
        ends=[]
        for j in wave:
            k=j['id']
            r=read(k)
            assert all(r[x]==v for x,v in j.items()) and not r['changed'],k
            assert r['thread'] and r['thread'] not in threads
            threads.add(r['thread'])
            assert r['launch']>=finish and (r['timeout'] or (r['usage'] and r['status']==0)),k
            ends.append(r['launch']+round(1e9*r['elapsed']))
            assert r['initial']['submit.py']==digest((STUDY/'submit.py').read_bytes())
            t=r['task']
            assert r['initial']['Spec.lean']==digest((ROOT/('compact' if t=='match' else t)/'Spec.lean').read_bytes())
            if t=='match':
                assert r['initial']['Fixed.lean']==digest(fixed())
                for i in range(1,7):assert r['initial'][f'Check{i}.lean']==digest(proof_check(i))
            else:
                assert r['initial']['Main.lean']==digest(harness(t,'train'))
                assert r['initial']['Check0.lean']==digest(checker())
            if r['arm']=='C':
                assert len({x['plan'] for i,x in attempts(r)})==1
            if t=='match':
                assert [int(x['name']) for i,x in attempts(r)]==list(range(1,7))
            last=0
            for a in r['attempts']:
                assert last<=a['start']<=a['end'],(k,a['name'])
                last=a['end']
                if 'src' in a:assert digest(a['src'])==a['sha']
                if not a['ok']:continue
                if r['arm'] in 'ACIS':assert a.get('proof')
                if r['arm']=='C':assert a['route']=='family' and a['plan']
                if 'proof' in a:
                    for line in a['ax']:
                        ax=line.split('#[')[1].rstrip(']').split(', ')
                        assert set(ax)<={'','Classical.choice','Quot.sound','propext'},line
                if t=='match':continue
                assert len(a['timings'])==len(TRAIN)
                score=st.geometric_mean(st.median(col) for col in zip(*a['timings'][1:]))
                assert score==a['score']
        finish=max(ends)
    return len(threads)


def audit_builds(local):
    wanted={}
    choices=nominations()
    put('choices',choices,True)
    meta=packed('placements')
    assert sorted(meta)==sorted(label(k,i) for k,i in selected(choices)+[(t,1) for t in TASKS])
    for k in [*TASKS,*ids(),*ids(True)]:
        builds=metadata(k)
        t=task_of(k)
        if k not in TASKS:
            r=read(k)
            assert set(map(int,builds))=={i for i,a in attempts(r)}, k
        for i,b in builds.items():
            name=label(k,i)
            if k in TASKS:assert b['sha']==digest(baseline(k))
            else:
                a=r['attempts'][int(i)-1]
                assert b['sha']==a['sha'] and b.get('ax')==a.get('ax')
                if t!='match':assert b['c']==a['files']['Solution.c']
            if t=='match':continue
            if k not in TASKS:
                assert ('ax' in b)==('proof' in a)
            if name in meta:
                v=meta[name]
                assert v['builds'][0]==b['linked'] and len(v['builds'])==4
                syms=[e['symbols'][v['worker']] for e in v['builds']]
                assert v['positions']==len({e['start']%64 for e in syms})
                assert v['stable']==(len({e['size'] for e in syms})==1)
                if t=='compact':
                    cap=v['capacity']
                    assert [x['live'] for x in cap]==[x['live'] for x in meta['compact-1']['capacity']]
                    assert all(x['slots']>=x['live'] for x in cap)
                linked=v['builds']
            else:
                linked=[b['linked']]
            for pad,e in zip(PADS,linked):
                if local:
                    f=path_for(k,i)/('bench'+(str(pad) if pad else ''))
                    assert e['bench']==digest(f.read_bytes())
                if k not in TASKS and (name in meta or not expensive(k,i)):
                    wanted[name,pad]=t+'-1'
    return wanted


def audit_times(wanted):
    data=packed('reserve')
    assert data['seeds']==RESERVE and data['shuffle']==ORDER
    rng=random.Random(ORDER)
    rows=iter(data['rounds'])
    for j in range(len(RESERVE)):
        for key in rng.sample(list(wanted),len(wanted)):
            name,pad=key
            r=next(rows)
            assert (r['id'],r['pad'],r['base'],r['rep'])==(name,pad,wanted[key],j)
            assert r['order']==rng.sample([name,wanted[key]],2)
            assert sorted(r['order'])==sorted(r['ns'])
            assert all(len(ts)==(10 if r['base']=='compact-1' else 4) and min(ts)>0 for ts in r['ns'].values())
    assert next(rows,None) is None
    return len(data['rounds'])


if __name__=='__main__':
    print(audit_inputs(),'independent sessions checked')
    summarize(True)
    if '--inputs' not in sys.argv:
        print(audit_times(audit_builds('--local' in sys.argv)), 'reserve pairs checked')
        from results import analyse
        analyse(True)
        from ordering import control
        from known import compare
        from delivery import summaries
        from placement_review import review
        review(True)
        summaries(True)
        put('orders',list(control()),True)
        put('known',list(compare()),True)
        if '--local' in sys.argv:
            for k,v in packed('known').items():
                for b,p in zip(v['builds'],PADS,strict=True):
                    filename='bench'+(str(p) if p else '')
                    assert digest((path_for(k,1)/filename).read_bytes())==b['bench']
