"""Summarise observed work without scoring any unseen or late candidate."""
from collections import Counter
from choices import put
from inspect_study import ids,read,attempts
import statistics as st
import sys


def effort(k):
    r=read(k)
    valid=attempts(r)
    verified=[(i,a) for i,a in valid if 'proof' in a]
    u=r['usage'] or {}
    spent=Counter()
    costs=[]
    prev=0
    for i,a in enumerate(r['attempts'],1):
        steps=Counter()
        for tag,t1,t2,status in a['steps']:
            steps[tag]+=t2-t1
        spent.update(steps)
        costs.append(dict(id=k,i=i,route=a['route'],name=a['name'],start=a['start'],end=a['end'],
                          gap=a['start']-prev,seconds=a['end']-a['start'],success=int(a['ok']),
                          late=int(a['end']>r['limit']),checked=int(bool(a.get('proof'))),
                          **{f:steps[f] for f in ['source','proof','harness','native','edge','time']}))
        prev=a['end']
    fam=[a for _,a in valid if a['route']=='family']
    def first(pairs):return pairs[0][1]['end'] if pairs else None
    return dict(id=k,block=int(k[0]),arm=k[1],task=r['task'],turn=r['elapsed'],
                timeout=int(r['timeout']),commands=sum(len(x)==3 for x in r['commands']),
                submissions=len(r['attempts']),completed=len(valid),verified=len(verified),
                family=len(fam),first=first(valid),firstV=first(verified),
                familyStart=fam[0]['start'] if fam else None,
                familyFirst=fam[0]['end'] if fam else None,
                familyNext=st.median(a['end']-a['start'] for a in fam[1:]) if len(fam)>1 else None,
                commandTotal=sum(spent.values()),failedSeconds=sum(c['seconds'] for c in costs if not c['success']),
                output=u.get('output_tokens'),cached=u.get('cached_input_tokens'),
                uncached=u['input_tokens']-u['cached_input_tokens'] if u else None,
                **{f:spent[f] for f in ['source','proof','harness','native','edge','time']}),costs


def matched(k):
    r=read(k)
    prev=0
    for j in range(1,7):
        sols=[(i,a) for i,a in attempts(r) if int(a['name'])>=j]
        charge=sols[0][1]['end'] if sols else r['limit']
        yield dict(id=k,block=k[0],arm=k[1],n=j,accepted=int(bool(sols)),
                   i=sols[0][0] if sols else None,charge=charge,marginal=charge-prev)
        prev=charge


def summarize(check=False):
    totals=[];costs=[]
    for k in ids()+ids(True):
        row,parts=effort(k)
        totals.append(row)
        costs+=parts
    put('effort',totals,check)
    put('commands',costs,check)
    put('matched',[x for k in ids(True) for x in matched(k)],check)


if __name__=='__main__':summarize('--check' in sys.argv)
