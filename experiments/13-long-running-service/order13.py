"""Pair each differently ordered request sequence and its unchanged control."""
from score13 import *

def order():
    rows=[];result=[]
    with (D/'history-runs.csv').open() as f:
        runs={(r['arm'],r['seed'],r['mix']):r for r in csv.DictReader(f)}
    with (D/'history-phases.csv').open() as f:
        phases={(r['arm'],r['seed'],r['mix'],r['phase']):r for r in csv.DictReader(f) if r['class']=='small'}
    for a in 'ABNP':
        points=defaultdict(list)
        for seed in map(str,range(2001,2010)):
            p=runs[a,seed,'shift'];q=runs[a,seed,'even']
            vals={k:float(p[k])/float(q[k]) for k in ('p99','cpu_ns','p50')}
            for m in ['ordinary','shift','even']:
                for i in ('0','1','2'):
                    vals[m+i]=float(phases[a,seed,m,i]['p99'])
            for k,v in vals.items():points[k].append(v)
            rows.append([a,seed,*np.round(list(vals.values()),5)])
        for k,v in points.items():
            result.append([a,k,*np.round(sorted(v)[1:8:3],5),max(v)])
    save('order','arm seed '+' '.join(vals),rows)
    save('order-summary','arm metric lo median hi maximum',result)

if __name__=='__main__':order()
