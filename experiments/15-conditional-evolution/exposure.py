"""Sensitivity to the workload mix and to paying for an additional differential gate."""
from score15 import *

def exposure(out):
    rec=records()
    trial=[load(D/'timings'/f'{i:02}.json') for i in range(31)]
    def gate_cost(r,a):
        return r['tests'][r[a]['proposal']]['wall']
    def price(seconds,saving):
        return max(0,int(np.ceil(seconds/saving))) if saving>0 else '-'
    rows=[]
    # Each invocation of a command class is repeated on both trees.
    # For one class only, double the count to keep four searches per bundle.
    with (out/'payback.csv').open() as p:
        costs={(r['pair'],r['stage']):float(r['total_extra']) for r in csv.DictReader(p) if r['price']=='1'}
    for stage,sel in [('all',slice(None)),('after',slice(15,None))]:
        for arm in 'BC':
            cost=costs['A'+arm,stage]
            extra=sum(gate_cost(r,arm) for r in rec[sel])
            for name in ['bundle','default','relaxed']:
                def elapsed(r,a):
                    return st.median(sum(x['ns'][a][j] for j in MIX[name]) for x in r['rounds'])/1e9
                saved=sum(elapsed(r,'A')-elapsed(r,arm) for r in trial[sel])*(1 if name=='bundle' else 2)
                rows.append([stage,arm,name,round(saved,6),cost,price(cost,saved),
                             round(extra,5),price(cost+extra,saved)])
    table(out,'exposure','stage arm mix saved_s net_cost bundles gate_s with_extra_gate',rows)
    noise=[]
    for i,r in enumerate(trial):
        # user, nice, system, idle, iowait, irq, softirq, steal
        ticks=np.array([rd['sibling'] for rd in r['rounds']])
        active=ticks[:,[0,1,2,5,6,7]].sum(axis=1)
        noise.append([i,int(active.sum()),int(ticks.sum()),int((active>0).sum()),int(active.max())])
    table(out,'sibling','step active total nonquiet_rounds max_active',noise)
if __name__=='__main__':exposure(D)
