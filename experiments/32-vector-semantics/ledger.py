"""Score the last saved submission at each release. No reruns of author programs."""
from kit import *
from statistics import median
from collections import Counter
def archive(group,name):return cli.read(D/group/(name+'.json.gz'))
def times(r):
    u=r.get('usage') or {}
    return dict(s=round(r['elapsed'],3),status=r['status'],limit=r['limit'],end_ns=r['start']+int(1e9*r['elapsed']),
        **{k:u.get(k) for k in ('input_tokens','cached_input_tokens','output_tokens')})
def report():
    stages=cli.read(D/'stages.json')
    ordered='public first third fourth last scan'.split()
    rows=[];curves=[];reviews=[];location=[]
    totals=Counter()
    groups={};reviewed={};auto={}
    for s in ordered:
        cases=stages[s]
        lean=archive('','lean-'+s)
        proof=archive('','proof-'+s)
        cost=sum(r['wall'] for r in lean)
        grades={}
        for k in cases:
            rev=archive('review',k)
            v=json.loads(rev['watched'].get('verdict.json','{}'))
            grades[k]={rev['ids'][int(j)]:a for j,a in v.get('ratings',{}).items()}
            reviews.append(dict(key=k,**times(rev),ratings=len(grades[k])))
            a,b,_=cli.read(D/'regions.json')[k]
            ls=loops(decode(path(k))[0])
            location.append(dict(key=k,start=a,end=b,found=int((a,b) in ls),candidates=len(ls),all=str(ls)))
        elapsed=sum(row['s'] for row in reviews)
        for w,record in proof.items():
            j=archive('jobs',w+'-'+s)
            total=totals[w]+j['elapsed']
            totals[w]=total
            results=groups.setdefault(w,[])
            successes=reviewed.setdefault(w,[])
            verified=auto.setdefault(w,[])
            checks=0
            for k in cases:
                answer=record[k]
                tests=answer['rows']
                checks+=sum(t['wall'] for t in tests)
                rating=grades[k].get(w,'-')
                accepted=rating=='YES' and answer['level']=='group'
                if accepted:results.append(k)
                # P2 packet phase proves only one of four entry phases.
                if accepted and k!='P2' and w[0]!='V':successes.append(k)
                match=accepted and len(tests)==2 and all(t['ok'] for t in tests)
                if match:
                    verified.append(k)
                    if w[0]=='V':
                        assert all(r['result']=='expression' for r in lean if r['key']==k)
                        successes.append(k)
            totals[w+'checks']+=checks
            totals[w+'kernel']+=cost if w[0]=='V' else 0
            rows.append(dict(author=w,stage=s,**times(j),claims=' '.join(record[k]['level'] for k in cases),
                reviews=' '.join(grades[k].get(w,'-') for k in cases),
                common_s=round(checks,4),kernel_s=round(cost if w[0]=='V' else 0,4)))
            extra=454 if w[0]=='V' else 0
            curves.append(dict(author=w,stage=s,author_s=round(total,2),V_setup_s=extra,
                common_s=round(totals[w+'checks'],4),kernel_s=round(totals[w+'kernel'],3),
                shared_review_s=round(elapsed,2),manual_packet=' '.join(results),replayed=' '.join(verified),
                route_groups=' '.join(successes),cold_author_s=round(total+extra,2)))
    for name,data in [('jobs',rows),('curves',curves),('reviews',reviews),('locations',location)]:
        cli.table(D/(name+'.csv'),data)
    scale=[]
    for k in ['u1','u2','u4','u8','R1','R3']:
        seq=[r for r in archive('','lean-'+('scale' if k.startswith('u') else 'public')) if r['key']==k]
        row=dict(key=k,n=len(seq))
        for name in ['vector_ops','cert_bytes','proof_bytes','decode','generate_or_read','render','model','replay','wall','cpu','rss']:
            row[name]=round(median(r[name] for r in seq),6)
        row['max_rss']=max(r['rss'] for r in seq)
        scale.append(row)
    cli.table(D/'scaling.csv',scale)
if __name__=='__main__':report()
