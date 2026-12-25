"""Recompute the session, cell, contrast and dependency tables from the raw archives."""
from grade import *
import csv, statistics as st
from collections import defaultdict
def table(path,rows):
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})

def deps(t,g):
    claims=set(re.findall(r'^theorem (\w+)',(E/t/'Claims.txt').read_text(),re.M))
    steps=set(re.findall(r'^def (\w+)',(E/t/'Steps.lean').read_text(),re.M))
    links=defaultdict(set)
    origin={}
    for a,kind,b,m in g['edges']:
        origin[b]=m
        if kind=='body':links[a].add(b)
    direct=links['answer']
    seen=set()
    todo=['answer']
    while todo:
        n=todo.pop()
        if n not in seen:
            seen.add(n)
            todo.extend(links[n])
    def relevant(names):
        return {n for n in names if (n in claims and origin.get(n)=='Proofs')
                or (n in steps and origin.get(n)=='Steps')}
    def join(ns):return ' '.join(sorted(ns))
    def lib(ns):
        return join(n for n in ns if n.startswith(('Array.','List.','Nat.','UInt64.','BitVec.'))
                    and not n.startswith(('Nat.Simproc','Nat.Linear','Nat.Omega')) and
                    origin.get(n,'').startswith(('Init.','Std.')))
    return dict(direct=join(relevant(direct)),indirect=join(relevant(seen)-direct),
        claims=join(relevant(seen)&claims),steps=join(relevant(seen)&steps),
        outside_body=join(relevant(origin)-seen),lib_direct=lib(direct),lib_other=lib(seen-direct))

def collect():
    rows,uses=[],[]
    for block in read(D/'freeze.json')['blocks']:
        for j in block:
            k,t=j['id'],j['task']
            r,x=observations(k)
            gs=grades(k)
            assert len(r['snapshots'])==len(gs)
            ok=[i for i,g in enumerate(gs) if g['ok']]
            for i in ok:uses.append(dict(id=k,draft=i+1,**deps(t,gs[i])))
            first=r['snapshots'][ok[0]][0] if ok else None
            u=r['usage']
            extra=sum(v for f,v in r['costs'].items() if f!='Task')
            cmds=[v for v in x['events'] if len(v)==3]
            src=x['sources'][ok[0] if ok else -1] if gs else ''
            names=re.findall(r'^(?:(?:private|protected|noncomputable) )?(?:theorem|lemma|def|abbrev|structure|inductive) ([^ (:{\n]+)',src,re.M)
            names=[n for n in names if n!='answer']
            rows.append(dict(**j,passed=int(bool(ok)),final=int(bool(gs and gs[-1]['ok'])),
                first=first,charged=first if ok else r['budget'],turn=r['elapsed'],timeout=int(r['timeout']),
                drafts=len(gs),winner=ok[0]+1 if ok else None,commands=len(cmds),
                checks=sum('lean ' in v[0] and 'Solution.lean' in v[0] for v in cmds),
                build=sum(r['costs'].values()),extra=extra,
                replay=sum(sum(g['costs'].values()) for g in gs),
                verify=sum(gs[ok[0]]['costs'].values()) if ok else None,
                cached=u['cached_input_tokens'] if u else None,
                uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
                output=u['output_tokens'] if u else None,
                reasoning=u.get('reasoning_output_tokens') if u else None,
                helpers=len(names),names=' '.join(names)))
    return rows,uses

def aggregate(rows):
    cells=[]
    effects=[]
    for t in tasks:
        by={a:[r for r in rows if r['task']==t and r['arm']==a] for a in 'ABCD'}
        for a,rs in by.items():
            assert [r['block'] for r in rs]==[1,2,3,4]
            avg=lambda k:st.mean(r[k] for r in rs) if all(r[k]!=None for r in rs) else None
            cells.append(dict(task=t,arm=a,passed=sum(r['passed'] for r in rs),final=sum(r['final'] for r in rs),
                **{k:avg(k) for k in ['charged','turn','uncached','cached','output','extra','replay','helpers']},
                blocks=' '.join(str(round(r['charged'],1)) for r in rs)))
        for a,b in zip('ABC','BCD'):
            diffs=[x['charged']-y['charged'] for x,y in zip(by[a],by[b])]
            gains=sum(r['passed'] for r in by[b])-sum(r['passed'] for r in by[a])
            marginal=st.mean(y['extra']-x['extra'] for x,y in zip(by[a],by[b]))
            without=[(sum(diffs)-v)/3 for v in diffs]
            net=st.mean(diffs)-marginal
            effects.append(dict(task=t,start=a,end=b,extra_passes=gains,saved=st.mean(diffs),
                min_drop=min(without),max_drop=max(without),faster=sum(d>0 for d in diffs),
                extra_build=marginal,net=net,eligible=int(gains==0 and min(without)>0 and net>0)))
    return cells,effects
def score(out):
    rows,uses=collect()
    cells,effects=aggregate(rows)
    by_draft={(r['id'],r['draft']):r for r in uses}
    changes=[]
    for r in rows:
        row=dict(id=r['id'],task=r['task'],arm=r['arm'])
        for label,key in [('first','winner'),('final','drafts')]:
            dep=by_draft.get((r['id'],r[key]),{})
            for name in ['claims','steps']:
                row[label+'_'+name]=dep.get(name,'')
        changes.append(row)
    table(out/'transitions.csv',changes)
    for k,v in zip(['attempts','dependencies','cells','contrasts'],[rows,uses,cells,effects]):table(out/(k+'.csv'),v)
if __name__=='__main__':score(D)
