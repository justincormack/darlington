"""Within-round workload sums and cumulative cost. Pair labels put comparator first."""
from ledger15 import *
import numpy as np

PAIRS=['AB','AC','BC']
MIX={'bundle':[0,1,3,4], 'default':[0,3], 'relaxed':[1,4], 'disabled':[2,5]}
def compilation(out):
    b={}
    result=[]
    for i,a,m in jobs():
        rec=load(buildfile(i,a,m))
        b[i,a,m]=rec
        assert (rec['step'],rec['arm'],rec['mode'])==(i,a,m)
        assert rec['tree']==load(file(i))[a]['proposal']
        assert (rec['incremental']=='1')==(m=='dev')
        if m!='dev':assert rec['rustc']
        result.append([i,a,m,rec['wall'],round(rec['user']+rec['sys'],3),rec['rss_kib'],
                       rec['text'],len(rec['crates']),rec['sha']])
    table(out,'builds','step arm mode wall cpu peak_kib text units sha',result)
    summary=[]
    for a in 'ABC':
        for m in ['dev','release']:
            seq=[b[i,a,m] for i in range(31)]
            wall=[v['wall'] for v in seq]
            cpu=sum(v['user']+v['sys'] for v in seq)
            summary.append([a,m,round(sum(wall),4),round(cpu,3),round(st.median(wall[1:]),4),
                            round(max(wall[1:]),4),sum(not v['crates'] for v in seq),
                            len({v['sha'] for v in seq}),max(v['rss_kib'] for v in seq)])
    table(out,'compile-summary','arm mode wall cpu median_change max_change noops unique max_kib',summary)
    repeats=[]
    for i in [0,15,30]:
        for a in 'ABC':
            before,after=[b[i,a,m] for m in ['release','repeat']]
            repeats.append([i,a,before['wall'],after['wall'],round(after['wall']-before['wall'],5),
                            int(after['sha']==before['sha'])])
    table(out,'repeats','step arm base repeat delta identical',repeats)
    return b

def times(i,tag,arms,bindings):
    r=load(D/tag/f'{i:02}.json')
    assert r['step']==i and len(r['rounds'])==9
    assert r['sha']==bindings
    assert all(r['truth'][a]==r['truth']['A'] for a in arms)
    assert all(sorted(rd['order'])==sorted(arms) for rd in r['rounds'])
    t=np.array([[rd['ns'][a] for a in arms] for rd in r['rounds']])
    assert t.shape==(9,len(arms),6) and np.all(t>0)
    return t/1e9

def costs(b):
    dev,clean=[np.array([[b[i,a,m]['wall'] for a in 'ABC'] for i in range(31)]) for m in ['dev','release']]
    span=np.zeros_like(dev)
    for r in csv.DictReader((D/'effort.csv').open()):
        span[int(r['step']),'ABC'.index(r['arm'])]+=float(r['span_s'])
    policy=np.array([[sum(r[a].get(k,0) for k in ['check','merge','repair']) for a in 'ABC'] for r in records()])
    return dev,clean,span,policy

def main(out):
    b=compilation(out)
    sections=load(D/'sections.json')
    assert len(sections)==31
    for i,r in enumerate(sections):
        assert r['step']==i and all(r[a]==b[i,a,'release']['sha'] for a in 'BC')
        assert (r['B']==r['C'])== (not r['changed'])
        assert r['textB']==r['textC'] and r['loadedB']==r['loadedC']
    values=np.array([times(i,'timings','ABC',{a:b[i,a,'release']['sha'] for a in 'ABC'}) for i in range(31)])
    samples=np.random.default_rng(1517).integers(0,9,size=(5000,31,9))
    totals=[]
    details=[]
    cumul=[]
    budgets=[]
    dev,clean,span,policy=costs(b)
    for name,keys in MIX.items():
        bundle=values[:,:,:,keys].sum(axis=3)
        med=np.median(bundle,axis=1)
        boot=np.median(bundle[np.arange(31)[None,:,None],samples],axis=2)
        for pair in PAIRS:
            x,y=['ABC'.index(a) for a in pair]
            difference=med[:,x]-med[:,y]
            same=np.array([b[i,pair[0],'release']['sha']==b[i,pair[1],'release']['sha'] for i in range(31)])
            if pair=='BC':same=np.array([r['loadedB']==r['loadedC'] for r in sections])
            for i in range(31):
                ratios=np.sort(bundle[i,:,y]/bundle[i,:,x])
                details.append([name,pair,i,*np.round(med[i,[x,y]]*1000,5),*np.round(ratios[[1,4,7]],6)])
            for stage,sel in [('all',slice(None)),('before',slice(15)),('after',slice(15,None))]:
                saved=difference[sel].sum()
                low,high=np.quantile((boot[:,sel,x]-boot[:,sel,y]).sum(axis=1),[.025,.975])
                totals.append([name,pair,stage,*np.round([med[sel,x].sum(),med[sel,y].sum(),saved,
                                100*saved/med[sel,x].sum(),low,high],6)])
                if name!='bundle':continue
                d,c,s,p=[(v[sel,y]-v[sel,x]).sum() for v in [dev,clean,span,policy]]
                # A repeated executable cannot earn causal credit over itself.
                benefit=np.where(same,0,difference)[sel].sum()
                for price in [0,1,10]:
                    cost=d+c+p+price*s
                    needed=max(0,int(np.ceil(cost/benefit))) if benefit>0 else '-'
                    budgets.append([stage,pair,price,*np.round([d,c,p,s,cost,benefit],6),
                                    needed,round(1000*benefit-cost,4)])
            if name=='bundle':
                cost=dev+clean+policy+span
                for i in range(31):
                    inc=slice(i+1)
                    cumul.append([pair,i,*np.round([difference[inc].sum(),np.where(same,0,difference)[inc].sum(),
                                  (cost[inc,y]-cost[inc,x]).sum()],6)])
    table(out,'summary','mix pair stage base_s candidate_s saved_s saved_pct low_s high_s',totals)
    table(out,'ratios','mix pair step base_ms candidate_ms second median eighth',details)
    table(out,'payback','stage pair price dev_extra clean_extra policy_extra span_extra total_extra saved_s bundles net_1000',budgets)
    table(out,'cumulative','pair step observed_s attributed_s cost_s',cumul)
if __name__=='__main__':main(D)
