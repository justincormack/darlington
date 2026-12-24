"""Derive all outcome tables from the archived gate, session and timing records."""
from evaluate import *
import csv, statistics as st
arms=['B','S','P','SP','R']
tasks=['covered','relaxed']
def table(out,name,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})

def score(out):
    base=load(D/'gates.json')
    checks=load(D/'controls.json')
    packets=load(D/'packets.json')
    times=load(D/'times.json')
    assert len(times)==40 and schedule()==load(D/'plan.json')
    samples=[]
    for t in tasks:
        ref=t+'-ref'
        fix=t+'-fix'
        carry=t+'-carry'
        assert classify(base[fix],base[ref],base[fix])==([],True,True)
        assert classify(base[ref],base[ref],base[fix])==([],True,False)
        assert len(classify(base[carry],base[ref],base[fix])[0])==(8 if t=='relaxed' else 0)
        names={ref,fix,*eligible(t)}
        for mode in [0,1]:
            rows=[r for r in times if r['task']==t and r['mode']==mode]
            assert [r['round'] for r in rows]==list(range(10))
            assert all(set(r['order'])==set(r['ns'])==names and len(r['order'])==len(names)
                       and min(r['ns'].values())>0 for r in rows)
            for k in sorted(names):
                obs=[r['ns'] for r in rows[1:]]
                ratios=sorted(x[k]/x[ref] for x in obs)
                samples.append(dict(task=t,mode=mode,id=k,median_ms=st.median(x[k] for x in obs)/1e6,
                    second=ratios[1],median=ratios[4],eighth=ratios[7],wins=sum(r<1 for r in ratios)))
    table(out,'runtime',samples)
    threads=set()
    attempts=[]
    for r,d in sessions():
        k,t,g=r['id'],r['task'],r['group']
        assert r['thread'] and r['thread'] not in threads
        threads.add(r['thread'])
        assert not r['changed']
        assert r['initial']==packets[t+g]['dir.rs']
        assert r['sha']==(r['edits'][-1][1] if r['edits'] else r['initial'])
        assert r['edits']==sorted(r['edits']) and all(0<=dt<=r['elapsed'] for dt,h in r['edits'])
        assert g=='R' or not r['served']
        m=load(D/'grades'/(k+'.json'))
        assert m['source']==r['sha'] and m['selection']==checks[t+'-ref']['selection']
        ref=base[t+'-ref']
        if 'obs' in m:
            assert len(m['obs']['cases'])==48 and len(m['obs']['counts'])==3
            wrong,same,savings=classify(m['obs'],ref,base[t+'-fix'])
        else:wrong,same,savings=[],False,False
        ok=m.get('passed')==132 and not wrong and same and m['integrated']
        joint=ok and savings
        early=r['edits'][0][0] if r['edits'] else None
        final=r['edits'][-1][0] if r['edits'] else None
        assert not ok or final is not None
        req=min(r['served'].values(),default=None)
        u=r['usage']
        assert u or r['timeout']
        attempts.append(dict(id=k,group=g,task=t,rep=r['rep'],integrated=int(m['integrated']),
           tests=m.get('passed',0),mismatches=len(wrong),tree_match=int(same),correct=int(ok),
           joint=int(joint),timeout=int(r['timeout']),first_edit=early,final_edit=final,
           charged_s=final if ok else 110,elapsed_s=r['elapsed'],versions=len(r['edits']),
           commands=len(r['commands']),requested=req,before=int(req is not None and early is not None and req<early),
           cached=u['cached_input_tokens'] if u else None,
           uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
           output=u['output_tokens'] if u else None))
    assert len(threads)==20
    table(out,'attempts',attempts)
    groups=[]
    for arm in arms:
        for task in tasks+['both']:
            subset=[r for r in attempts if r['group']==arm and (task=='both' or r['task']==task)]
            def values(col):return [r[col] for r in subset if r[col]!=None]
            groups.append(dict(group=arm,task=task,n=len(subset),correct=sum(values('correct')),
                joint=sum(values('joint')),timeouts=sum(values('timeout')),requested=len(values('requested')),
                early=sum(values('before')),charged_s=st.mean(values('charged_s')),
                elapsed_s=st.mean(values('elapsed_s')),metered=len(values('output')),
                cached=sum(values('cached')),uncached=sum(values('uncached')),output=sum(values('output'))))
    table(out,'groups',groups)
    contrasts=[]
    for a,b in [('B','S'),('P','SP'),('B','P'),('S','SP'),('B','R'),('SP','R')]:
        for task in tasks+['both']:
            def group(k):return next(r for r in groups if r['group']==k and r['task']==task)
            first,second=group(a),group(b)
            row=dict(start=a,end=b,task=task)
            for col in ['correct','joint','charged_s','elapsed_s','uncached','output']:
                row[col]=second[col]-first[col] if first['metered']==second['metered']==first['n'] or col not in ['uncached','output'] else None
            contrasts.append(row)
    table(out,'effects',contrasts)
if __name__=='__main__':score(D)
