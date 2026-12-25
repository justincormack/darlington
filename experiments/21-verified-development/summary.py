"""Check how sensitive the history is to each block. Keep completion and cost separate."""
from lineage import *
def cumulative(rows):
    by={r['id']:r for r in rows}
    data=[]
    for i in range(1,7):
        for a in 'ABCD':
            def part(b,arm):return [by[str(b)+arm+s] for s in stages[:i]]
            row=dict(step=i,stage=stages[i-1],arm=a)
            for f in ['passV','passF','finalV','finalF']:
                row[f]=sum(all(v[f] for v in part(b,a)) for b in range(1,5))
            for f in measures:
                vals=[total(part(b,a),f) for b in range(1,5)]
                row[f]=st.mean(vals) if None not in vals else None
                matches=[]
                for b,val in enumerate(vals,1):
                    base=part(b,'A')
                    earlier=total(base,f)
                    gate='passF' if f=='chargeF' else 'passV'
                    if earlier!=None and val!=None and all(x[gate] for x in base+part(b,a)):
                        matches.append(earlier-val)
                row[f+'_pairs']=len(matches)
                row[f+'_saving']=st.mean(matches) if matches else None
                row[f+'_wins']=sum(x>0 for x in matches)
            data.append(row)
    return data
def by_stage(rows):
    estimates=[]
    for s in stages:
        rs=[r for r in rows if r['stage']==s]
        counts=[r['seconds'] for r in rs]
        estimates.append(dict(stage=s,n=len(rs),**{k:total(rs,k) for k in flags},
            trained=sum(r['trained'] for r in rs),early=sum(r['early'] for r in rs),
            mean_seconds=st.mean(counts),min_seconds=min(counts),max_seconds=max(counts),
            mean_V=average(rs,'chargeV'),mean_F=average(rs,'chargeF'),
            first_gt_last=sum(r['passV']>r['finalV'] for r in rs)))
    return estimates
def summarize(out):
    banned=load(D/'review.json')['excluded']
    rt=ratios()
    rows=[outcome(k,rt,banned) for s in stages for k in sorted(labels(s))]
    table(out/'cumulative.csv',cumulative(rows))
    table(out/'stages.csv',by_stage(rows))
if __name__=='__main__':summarize(D)
