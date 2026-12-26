"""Build the registered paired contrasts from raw receipts and review decisions."""
from bindings import *
from collections import Counter

held_ids=set(i for g in held for i in groups[g].split())
reps=set(reg['reps'].values())
modes=('blind','hint')
originals=set(case)

def full(rows,keys=originals):
    return {i for i in keys if all(rows[i+'.'+pad]['result']['status']=='ok' for pad in ('0','32'))}
def number(xs):
    return ' '.join(sorted(xs))
def timing(selected,limit):
    eligible=sorted((n['worst'],i) for i in selected for n in case[i].get('nominations',[]) if n['seconds']==limit)
    return dict(eligible=len(eligible),best=eligible[0][0] if eligible else '',worker=eligible[0][1] if eligible else '')
def read_notes(j):
    f=D/'review'/f'{j}.json.gz'
    if not f.exists():return []
    r=read(f)
    return [json.loads(x) for x in r['watched'].get('reviews','').splitlines()]
def costs():
    for f in sorted([*D.glob('??-*.json.gz'),*(D/'review').glob('??.json.gz')]):
        a=read(f)
        u=a['usage'] or {}
        yield dict(job=a['key'],budget=a['limit'],elapsed=round(a['elapsed'],3),
            prep=round(a['prep'],4),child_cpu=round(a['child_cpu'],4),status=a['status'],
            commands=len([k for k in a['commands'] if len(k)>1]),
            input_tokens=u.get('input_tokens',''),cached=u.get('cached_input_tokens',''),
            output_tokens=u.get('output_tokens',''))
def delta(xs,ys,targets):
    return sum(i in ys and i not in xs for i in targets)
def summarize():
    decisions=read(D/'judgments.json')
    scores=[]; effects=[]; tests=[]; coverage=[]; failures=[]; transitions=[]; costs_checks=[]
    for j in jobs:
        author=0
        notes=read_notes(j)
        prev={m:set() for m in modes}
        for s in range(4):
            key=f'{j}-{s}'
            author_run=read(archive(j,s))
            author+=author_run['elapsed']+author_run['prep']
            assessment=decisions[key]
            audit=read(D/'review'/f'{j}.json.gz')
            review=audit['prep']+(notes[s]['at'] if len(notes)>s else audit['elapsed'])
            q=read(path(j,s,False))
            bad={f for f,r in faults.items() if r['classification']=='bad' and any(q[m]['rows'][f]['result']['status']=='ok' for m in modes)}
            for m in modes:
                rows=q[m]['rows']
                assert set(rows)==set(roles)|set(faults)
                raw=full(rows)
                matched={i for i in raw if all(positions(rows[k]['result'],k) for k in [i+'.0',i+'.32'])}
                excluded=set(assessment['exclude'].get(m,[]))|set(assessment['exclude'].get('both',[]))
                valid=matched-excluded
                passed=valid if not bad and s<len(notes) else set()
                ident=dict(job=key,mode=m)
                charge=109 if m=='hint' else 0
                scores.append(dict(**ident,author=round(author,2),review=round(review,2),sidecar=charge,
                    cumulative=round(author+review+charge,2),raw=len(raw),mapped=len(matched),reviewed=len(valid),
                    escapes=number(bad),covered=len(passed),seen=len(passed-held_ids),
                    unseen=len(passed&held_ids),primary=len(passed&reps),representatives=number(passed&reps),
                    all_ids=number(passed)))
                for i in sorted(case):
                    rs=[rows[k+'.'+p]['result'] for k in [i] for p in ('0','32')]
                    coverage.append(dict(**ident,id=i,held=int(i in held_ids),primary=int(i in reps),
                        pad0=rs[0]['status'],pad32=rs[1]['status'],mapped=int(i in matched),
                        reviewed=int(i in valid),admit=int(i in passed)))
                    if i not in passed:
                        failures.append(dict(**ident,id=i,reason=(
                            str(next((r.get('reason',r.get('why','unknown')) for r in rs if r['status']!='ok'),'unknown'))[:180]
                            if i not in raw else 'mapping' if i not in matched else 'audit' if i in excluded else 'version')))
                for f,meta in faults.items():
                    original=rows[meta['parent']+'.0']['result']
                    result=rows[f]['result']
                    tests.append(dict(**ident,edit=meta['name'],kind=meta['classification'],parent=meta['parent'],
                        original=original['status'],decision=result['status']))
                if s:
                    targets=set(groups[seen(j,s)[-1]].split())
                    earlier=set(i for g in seen(j,s-1) for i in groups[g].split())
                    transitions.append(dict(**ident,released=number(targets),prior=len(targets&prev[m]),
                        now=len(targets&passed),gained=delta(prev[m],passed,targets),
                        lost=delta(passed,prev[m],earlier),gained_reserve=delta(prev[m],passed,held_ids),
                        lost_reserve=delta(passed,prev[m],held_ids)))
                prev[m]=passed
                for split,ids in [('all',originals),('reserve',held_ids),('development',originals-held_ids)]:
                    for limit in [50,105]:
                        base=timing(ids,limit)
                        effects.append(dict(**ident,split=split,deadline=limit,baseline=base['best'],
                            baseline_id=base['worker'],**timing(ids&passed,limit)))
                costs_checks.append(dict(**ident,wall=q[m]['wall'],cpu=q[m]['cpu'],
                    originals=sum(rows[k]['seconds'] for k in roles),controls=sum(rows[k]['seconds'] for k in faults)))
    return dict(scores=scores,effects=effects,tests=tests,coverage=coverage,failures=failures,
           repairs=transitions,machine=costs_checks,costs=list(costs()))

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        for k,rows in summarize().items():
            f=D/(k+'.csv')
            out=Path(tmp)/f.name
            table(out,rows)
            if 'write' in sys.argv:shutil.copy(out,f)
            assert f.read_bytes()==out.read_bytes(),k
            print(k,len(rows))
