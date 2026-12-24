"""Derive tables from recorded attempts and paired measurements."""
from evaluate import *
import csv, difflib, math

def table(out,name,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})

def churn(f):
    a=(E/'common/update.rs').read_text().splitlines()
    b=f.read_text().splitlines()
    changes=difflib.SequenceMatcher(None,a,b,autojunk=False)
    return sum(j-i+l-k for op,i,j,k,l in changes.get_opcodes() if op!='equal')

def performance(out):
    timing=load(D/'times.json')
    meta=load(D/'checks.json')
    assert len(timing)==80
    result={}
    rows=[]
    for t in jobs:
        arms={k for k,v in meta[t].items() if v['ok']}
        for g,job in enumerate(jobs[t]):
            block=[r for r in timing if (r['task'],r['geometry'])==(t,g)]
            assert [r['round'] for r in block]==list(range(10))
            assert len({r['hash'] for r in block})==1
            for r in block:
                assert r['inputs']==list(job) and set(r['ns'])==set(r['order'])==arms
                assert len(r['order'])==len(arms) and min(r['ns'].values())>0
            for k in sorted(arms):
                ns=[r['ns'] for r in block[1:]]
                ref=targets[t]
                q=sorted(a[k]/a[ref] for a in ns)
                old=st.median(a[k]/a['marks'] for a in ns) if 'marks' in arms else ''
                losses=sum(v>1 for v in q)
                record=dict(task=t,id=k,geometry=g,ns=st.median(a[k]/job[-1] for a in ns),
                    control=ref,second=q[1],median=q[4],eighth=q[7],losses=losses,relative_marks=old)
                rows.append(record)
                result.setdefault((t,k),[]).append(record)
    table(out,'performance',rows)
    return result

def score(out):
    perf=performance(out)
    meta=load(D/'checks.json')
    records=[]
    early=load(D/'drafts.json')
    for x,d in sessions():
        t,k=x['task'],x['id']
        ok=meta[t][k]['ok']
        if ok:
            assert x['sha']==meta[t][k]['source']
            assert x['edits']
        u=x['usage']
        elapsed=x['elapsed']
        edit=x['edits'][-1][0] if x['edits'] else None
        first=min([edit if ok else 110]+[r['time'] for r in early if r['id']==k and r['meta']['ok']])
        if u:assert u['input_tokens']>=u['cached_input_tokens']>=0
        paired=perf.get((t,k),[])
        regression=all(r['median']>1.10 and r['losses']>=7 for r in paired) if ok else None
        records.append(dict(id=k,group=x['group'],task=t,rep=x['rep'],accepted=int(ok),timeout=int(x['timeout']),
            first_s=first,file_s=edit if ok else None,capped_s=edit if ok else 110,turn_s=elapsed,
            commands=len(x['commands']),versions=len(x['edits']),lines=churn(d/'update.rs'),
            input=u['input_tokens'] if u else None,cached=u['cached_input_tokens'] if u else None,
            uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
            output=u['output_tokens'] if u else None,
            ratio0=paired[0]['median'] if ok else None,ratio1=paired[1]['median'] if ok else None,
            regression=int(regression) if ok else None))
    table(out,'attempts',records)
    groups=[]
    for g in 'ABCD':
        rows=[x for x in records if x['group']==g]
        def values(key):return [r[key] for r in rows if r[key]!=None]
        def median(key):return st.median(values(key)) if values(key) else None
        groups.append(dict(group=g,n=len(rows),passes=sum(values('accepted')),timeouts=sum(values('timeout')),
            regressions=sum(values('regression')),first_s=median('first_s'),file_s=median('file_s'),restricted_mean_s=st.mean(values('capped_s')),
            turn_s=median('turn_s'),commands=median('commands'),lines=median('lines'),
            extra_versions=sum(max(0,n-1) for n in values('versions')),
            metered=len(values('input')),input=sum(values('input')),cached=sum(values('cached')),
            uncached=sum(values('uncached')),output=sum(values('output'))))
    table(out,'groups',groups)
if __name__=='__main__':score(D)
