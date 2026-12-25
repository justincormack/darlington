"""Offline audit. Recompute oracle results, session gates, nominations and paired summaries."""
from results import *
from launch import schedule
from records23 import archive
from discover import corpus

def archives(keys):
    threads=set()
    last=0
    for wave in PLAN['waves']:
        ends=[]
        for j in wave:
            k=j['key']
            if k not in keys:continue
            r=trial(k)
            assert all(r[f]==v for f,v in j.items()),k
            assert r['start']>=last and not r['changed'] and r['thread'] and r['thread'] not in threads,k
            threads.add(r['thread'])
            ends.append(r['start']+int(r['elapsed']*1e9))
            assert r['status']==-9 or (r['status']==0 and r['usage']),k
            ini=r['initial']
            t=j['task']
            assert ini['Spec.lean']==sha(source(t,'Spec')) and ini['Start.lean']==sha(source(t))
            assert ini['Check.lean']==PLAN['checker'] and ini['Main.lean']==sha(harness(t,'training'))
            assert ini['submit.py']==PLAN['files']['submit.py']
            for f,a in [('winner.txt','B'),('history.csv','C'),('rules.py','F1F2'),('probe.py','F1F2')]:
                assert (f in ini)==(j['arm'] in a)
                if f in ini:assert ini[f]==PLAN['files'][('data/' if f.endswith(('.csv','.txt')) else '')+f]
            prev=0
            for a in r['attempts']:
                assert prev<=a['start']<=a['end'],k
                prev=a['end']
                if 'src' in a:assert sha(a['src'])==a['sha']
                if not a['ok']:continue
                assert len(a['timings'])==len(SEEDS['training'])
                assert all(len(ns)==8 and min(ns)>0 for ns in a['timings'])
                assert a['score']==st.geometric_mean(st.median(xs) for xs in zip(*a['timings'][1:]))
                live,slots=a['capacity']
                assert slots>=live
                assert a['storage']==(slots<=(2 if t=='partition' else 3)*live+160)
                assert a['blocked']==bool(r['arm']=='F2' and a.get('flags'))
                assert ('flags' in a)==(r['arm'] in ['F1','F2'])
                if 'proof' in a:
                    assert len(a['ax'])==2
                    for line in a['ax']:
                        assert set(line.split('#[')[1].rstrip(']').split(', '))<={'','propext','Quot.sound','Classical.choice'}
        if ends:last=max(ends)
    print(len(threads),'fresh sessions checked',flush=True)

def inputs():
    assert schedule()==PLAN['waves'] and PLAN['seeds']==SEEDS
    assert sha(CHECK)==PLAN['checker'] and TOOL==PLAN['tool']
    for f,h in PLAN['files'].items():assert sha((ROOT/f).read_bytes())==h,f
    assert PLAN['sums']=={t:{kind:sums(t,kind) for kind in SEEDS} for t in TASKS}
    assert records(DATA/'split.csv')==[r for r,o,a in corpus()]
    seen=set()
    for j in range(1,4):
        d=read(DATA/f'discovery{j}.json.gz')
        assert not d['changed'] and d['thread'] not in seen and d['status']==0
        seen.add(d['thread'])
        assert d['watched']['predictions.md']==(DATA/f'discovery{j}.txt').read_text()
        assert {k[:-5] for k in d['initial'] if k.endswith('compact.lean') or re.match(r'\d[A-D]compact-\d+\.lean$',k)}=={r['id'] for r in records(DATA/'split.csv') if str(j) in r['samples']}

def builds(local):
    placed=read(DATA/'placements.json.gz')
    assert set(placed)==nominated(nominations())
    helper_data=read(DATA/'helpers.json')
    assert 'l_finishRuns' in helper_data['runs-1'][0]
    for name,positions in helper_data.items():
        assert placed[name]['padBeforeSpec']
        assert len(positions)==4
        for sym in positions[0]:
            assert len({m[sym][0]%64 for m in positions})==4
            assert len({m[sym][1] for m in positions})==1
        if local:
            for pad,expect in zip(PADS,positions):
                syms={line.split()[-1]:[int(x,16) for x in line.split()[:2]]
                      for line in run(OUT/name,'nm','-S','--defined-only',binname(pad)).stdout.splitlines()
                      if line.endswith((' l_encode',' l_finishRuns'))}
                assert syms==expect
    count=proof=0
    for k in [*TASKS,*JOBS]:
        for (i,a),b in zip(entries(k),meta(k),strict=True):
            assert b['source']==a['sha'] and b['i']==i
            if k not in TASKS:
                assert a.get('ax')==b['ax'] and b['c']==a['files']['Solution.c']
                count+=1
                proof+=int('proof' in a)
            name=b['id']
            if name in placed:
                v=placed[name]
                assert v['builds'][0]==b['build'] and len(v['builds'])==4
                syms=[x['symbols'][v['symbol']] for x in v['builds']]
                assert v['positions']==[s['start']%64 for s in syms]
                assert v['complete']==(len(set(v['positions']))==4 and len({s['size'] for s in syms})==1)
            if k not in TASKS:
                base=meta(b['task'])[0]
                assert [g['live'] for g in b['diag']]==[g['live'] for g in base['diag']]
            assert all(g['slots']>=g['live'] for g in b['diag'])
    print(count,'measured submissions,',proof,'proofs,',len(placed),'placement sets',flush=True)
    return cases(local)

def audit(local):
    inputs()
    archives(JOBS)
    jobs=builds(local)
    rows=read(DATA/'pairs.json.gz')['rows']
    for row,order in zip(rows,schedule_measure(jobs),strict=True):
        assert tuple(row[f] for f in ['rep','seed','name','task','pad','order'])==order
        assert len(row['ns'])==2 and all(len(v)==8 and min(v)>0 for v in row['ns'])
    print(len(rows),'paired observations',flush=True)
    analyse(True)
    from comparisons import compare
    compare(True)

if __name__=='__main__':
    if '--progress' in sys.argv:archives([k for k in JOBS if archive(k).exists()])
    elif '--inputs' in sys.argv:inputs()
    else:audit('--local' in sys.argv)
