"""Score each independent implementation, with full time through the shared review."""
from score import *
from collections import Counter

def analyze():
    runs=index('first.json.gz')|index('second.json.gz')
    trace=index('trace.json.gz')['items']
    assert all(not any(t[i] for i in ['errors','unhit','unknown']) for t in index('trace-summary.json'))
    results=[]
    native={n:index('native-'+n+'.json') for n in ('pair','bitmap')}
    for k in keys+[i+'v' for i in keys]:
        authors=archive(k)
        assert 0<capture(k)<=60 and float(authors['watched']['saved.'+assign[k[:2]][0]+'.time'])<=180
        assert not authors['changed']
        timing=native[op(k)]
        tests=timing['tests'][k]
        for p in ['0','32']:
            assert tests[p]['status']==0 and tests[p]['sha256']==hashfile(W/k/(p+'.so'))
        for r in [a for a in 'ABCDS' if a in runs[k]]:
            v=runs[k][r]
            rec=capture(k) if r in 'CD' and len(k)==2 else 0
            review=0
            if v['ok']:
                audit=index('review/'+k+'.json.gz')
                assert audit['watched']['verdict.txt'].strip().startswith('YES'),k
                assert digest(v['headers']) in audit['maps']
                assert all(x['ok'] for x in v['attempts'][-1]['batch'])
                for pad in [0,32]:
                    assert any(t['case']==dict(key=k,pad=pad,op=op(k),headers=v['headers']) and
                               t['binary']==tests[str(pad)]['sha256'] for t in trace)
                review=audit['elapsed']
            t=v.get('active',v['wall'])+rec+review
            spent=t
            if 'session' in v:
                spent=v['session']+v['wall']+rec+review
            results.append(dict(key=k,route=r,ok=int(v['ok']),record=rec,checker=v['wall'],
                                manual=v.get('session',0),review=review,deadline=t,spent=spent,
                                ratio=timing['summary'][k]['worst']))
    return results
def printout(rows):
    for name,group in [('pairs',keys[:6]),('transfer',keys[8:10]),('inline',keys[6:8]+keys[10:]),
                       ('intended',keys[:6]+keys[8:10]),('all',keys)]:
        for r in 'ABCD':
            a=[x for x in rows if x['key'][:2] in group and x['route']==r]
            print(name,r,*[str(sum(y['ok'] for y in a if len(y['key'])==n)) for n in (2,3)],
                  *(round(sum(y[f] for y in a),2) for f in ('record','checker','manual','review','spent')),
                  'first',round(sum(y['spent'] for y in a if len(y['key'])==2),2))
    costs={}
    for name in ['authors','jobs','login','review']:
        jobs=[cli.read(p) for p in (D/name).glob('*.json.gz')]
        assert all(v['status']==0 and v['usage'] for v in jobs)
        costs[name]=dict(sessions=len(jobs),seconds=sum(v['elapsed'] for v in jobs),
                         usage=dict(sum((Counter(v['usage']) for v in jobs),Counter())))
    cli.write(D/'costs.json',costs)
    cli.table(D/'delivery.csv',({k:round(v,5) if isinstance(v,float) else v for k,v in x.items()} for x in rows))
    cumulative=[]
    for scope,cohort in [('intended',keys[:6]+keys[8:10]),('all',keys)]:
        for r in 'ABCD':
            t=count=0
            for x in rows:
                if x['key'][:2] not in cohort or x['route']!=r:continue
                if x['ok']:count+=1
                cumulative.append(dict(scope=scope,route=r,key=x['key'],delivered=x['ok'],coverage=count,
                                       first=round(t+x['deadline'],4) if x['ok'] else '',spent=round(t+x['spent'],4)))
                t+=x['spent']
    cli.table(D/'cumulative.csv',cumulative)
    curve=[]
    for phase in (2,3):
        for n in ('pair','bitmap'):
            cohort=[x for x in rows if len(x['key'])==phase and op(x['key'])==n]
            for r in 'ABCD':
                for cap in ([60,180,300] if phase==2 else [60,120]):
                    eligible=[x for x in cohort if x['route']==r and x['ok'] and x['deadline']<=cap]
                    best=min(eligible,key=lambda x:x['ratio'],default=None)
                    curve.append(dict(build=phase-1,op=n,route=r,cap=cap,
                                      coverage=' '.join(x['key'] for x in eligible),
                                      best=best['key'] if best else '',ratio=round(best['ratio'],6) if best else ''))
    cli.table(D/'checkpoints.csv',curve)
if __name__=='__main__':printout(analyze())
