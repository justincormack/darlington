"""Check archived trials, replay identities, complete output digests and measurement order."""
from measure24 import *
from collections import Counter
import io

def publish(name,rows,check):
    target=DATA/(name+'.csv')
    rows=[{k:round(v,6) if isinstance(v,float) else v for k,v in r.items()} for r in rows]
    if not check:table(target,rows)
    else:
        f=io.StringIO()
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        assert target.read_text()==f.getvalue(),name

def successes(k):
    return [(i,a) for i,a in entries(k) if a['end']<=trial(k)['limit']]

def archives(keys):
    threads=set()
    for k in keys:
        j=JOBS[k]
        r=trial(k)
        assert r['thread'] and r['thread'] not in threads
        threads.add(r['thread'])
        assert all(r[f]==v for f,v in j.items()) and not r['changed']
        assert sha(r['prompt'])==M['prompts'][k]
        t=j['task']
        for f,v in [('Spec',spec(t)),('Start',text(t,'Start')),('Check',CHECK),('Main',main(t,'train'))]:
            assert r['initial'][f+'.lean']==sha(v)
        for f in ['submit.py','meter.py','Meter.c']:
            assert (f in r['initial'])==(f=='submit.py' or r['arm']!='A')
            if f in r['initial']:assert r['initial'][f]==sha((ROOT/f).read_bytes())
        last=0
        for i,a in enumerate(r['attempts'],1):
            assert last<=a['start']<=a['end']
            last=a['end']
            if 'src' in a:assert a['sha']==sha(a['src'])
            if not a['ok']:continue
            assert ('flags' in a)==(r['arm']!='A')
            assert a['blocked']==bool(j['arm']=='C' and a['flags'])
            assert len(a['timings'])==4 and all(len(row)==16 and min(row)>0 for row in a['timings'])
            assert a['score']==st.geometric_mean(st.median(row) for row in zip(*a['timings'][1:]))
            if 'proof' in a:assert len(a['ax'])==2
            assert not re.search(r'(?m)^\s*(?:axiom |partial |unsafe |set_option|extern |run_cmd|#|elab |syntax |macro |attribute)',a['src'])
    print(len(threads),'fresh trials checked')

def effort(k):
    r=trial(k)
    u=r['usage'] or {}
    tags=Counter()
    commands=[]
    for i,a in enumerate(r['attempts'],1):
        steps=Counter()
        for tag,x,y,code in a['steps']:steps[tag]+=y-x
        tags.update(steps)
        commands.append(dict(key=k,i=i,name=a['name'],start=a['start'],end=a['end'],ok=int(a['ok']),
            late=int(a['end']>r['limit']),proofPassed=int('proof' in a),warnings=len(a.get('flags',[])),
            **{t:steps[t] for t in ['source','proof','native','harness','probeBuild','probe','edge','time']}))
    good=successes(k)
    return dict(key=k,arm=r['arm'],task=r['task'],block=r['block'],status=r['status'],elapsed=r['elapsed'],
                attempts=len(commands),tested=len(good),verified=sum('proof' in a for i,a in good),
                workers=len({x['build']['worker'] for x in meta(k)}),
                warnings=sum(bool(a.get('flags')) for i,a in good),blocked=sum(a['blocked'] for i,a in good),
                failedTime=sum(a['end']-a['start'] for a in r['attempts'] if not a['ok']),
                source=tags['source'],proof=tags['proof'],build=tags['native']+tags['harness'],
                check=tags['probeBuild']+tags['probe'],test=tags['edge']+tags['time'],
                cached=u.get('cached_input_tokens'),uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
                output=u.get('output_tokens')),commands

def check_replay():
    fingerprints={t:{seed:sha(exact(t,seed)) for seed in RESERVE} for t in TASKS}
    from follow import variants
    counts=Counter()
    for k in [*JOBS,*CONTROLS,*EXTRA]:
        t='runs' if k in EXTRA else task(k)
        if k in EXTRA:
            src=variants()[EXTRA.index(k)]
            rows=[(0,dict(src=src,sha=sha(src),proof=True))]
            names={k}
        else:
            rows=list(entries(k))
            names=wanted(k)
        for (i,a),b in zip(rows,meta(k),strict=True):
            assert b['source']==a['sha'] and b['i']==i
            if i:
                assert b['solution']==a['files']['Solution.c'] and b['ax']==a.get('ax')
                counts['rebuilds']+=1
                counts['proofs']+=int(bool(b['ax']))
            else:assert b['ax']
            if b['ax']:
                assert len(b['ax'])==2 and all(x.startswith('AX ') and 'sorryAx' not in x for x in b['ax'])
            for seed,g in zip(RESERVE,b['diag'],strict=True):
                assert g['seed']==seed and g['exact']==fingerprints[t][seed]
                dims=expected(t,'reserve',seed)[1]
                assert [x['live'] for x in g['rows']]==[r for n,r in dims]
                assert all(x['capacity']>=x['live'] and not x['mismatch'] for x in g['rows'])
                assert g['flags']==[list(f) for f in meter.flags(t,g['rows'],[n for n,r in dims])]
                counts['calls']+=len(g['rows'])
            if b['id'] in names:
                v=read(pfile(b['id']))
                assert v['builds'][0]==b['build']
                symbols=[q['symbols'][v['symbol']] for q in v['builds']]
                assert v['offsets']==[q['start']%64 for q in symbols]
                assert v['complete'] and len(set(v['offsets']))==4 and len({q['size'] for q in symbols})==1
                counts['placements']+=1
    print(dict(counts))

def audit(local):
    assert json.loads(json.dumps(manifest()))==M
    archives(JOBS)
    check_replay()
    if local:verify_links()
    rows=read(DATA/'pairs.json.gz')['rows']
    for row,expected_order in zip(rows,schedule_pairs(),strict=True):
        assert tuple(row[f] for f in ['rep','seed','name','task','pad','order'])==expected_order
        assert len(row['ns'])==2 and all(len(col)==16 and min(col)>0 for col in row['ns'])
    print(len(rows),'shuffled pairs')
    from results import analyse
    analyse(True)

if __name__=='__main__':
    if '--progress' in sys.argv:archives([k for k,j in JOBS.items() if path(j).exists()])
    else:audit('--local' in sys.argv)
