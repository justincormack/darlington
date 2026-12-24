"""All units in the cost model are seconds. A bundle is a sum within a paired round."""
from ledger import *
from builds import jobs,buildfile
import numpy as np
def builds(dest):
    out=[]
    records={}
    for i,a,m in jobs():
        b=load(buildfile(i,a,m))
        records[i,a,m]=b
        assert (i,a,m)==(b['step'],b['arm'],b['mode'])
        assert b['tree']==load(D/'steps'/f'{i:02}.json')[a]['proposal']
        assert (b['incremental']=='1')==(m=='dev')
        assert (m=='dev')==('--release' not in b['command'])
        if m!='dev':assert b['rustc'] and len(b['crates'])>10
        out.append([i,a,m,b['wall'],round(b['user']+b['sys'],3),b['rss_kib'],b['bytes'],b['text'],
                    len(b['crates']),b['sha']])
    table(dest,'compile','step arm mode wall cpu rss_kib bytes text units sha',out)
    return records
def metrics(dest,records):
    # shape: revision, paired round, arm, command
    t=[]
    slow=[]
    for i in range(51):
        r=load(D/'runtime'/f'{i:02}.json')
        assert len(r['rounds'])==9 and r['step']==i
        for a in 'ABC':
            assert r['sha'][a]==records[i,a,'release']['sha']
            assert r['truth'][a]==r['truth']['A'] and r['valid'][a]
        t.append([[x['times'][a] for a in 'ABC'] for x in r['rounds']])
        for j,x in enumerate(r['rounds']):
            assert sorted(x['order'])==list('ABC')
            s=x['sibling']
            slow.append([i,j,''.join(x['order']),sum(s)-s[3],sum(s)])
    table(dest,'siblings','step round order busy_ticks ticks',slow)
    t=np.array(t,dtype=float)/1e9
    assert t.shape==(51,9,3,5) and np.all(t>0)
    case=[]
    for i in range(51):
        for j in range(5):
            m=t[i,:,:,j]
            case.append([i,j,*np.round(np.median(m,axis=0)*1000,4),*np.round(np.median(m[:,1:]/m[:,0,None],axis=0),5)])
    table(dest,'cases','step case A_ms B_ms C_ms BA CA',case)
    return t
PAIRS=['AB','AC','BC']
def effort():
    x=np.zeros((51,3))
    for row in csv.DictReader((D/'effort.csv').open()):
        for a in ('BC' if row['arm']=='shared' else row['arm']):
            x[int(row['step']),'ABC'.index(a)]+=float(row['seconds'])
    return x
def model(dest):
    records=builds(dest)
    t=metrics(dest,records)
    steps0=steps()
    maintenance=np.array([[sum(row[a].get(field,0) for field in ['merge','check']) for a in 'ABC'] for row in steps0])
    active=effort()
    dev,clean=[np.array([[records[i,a,m]['wall'] for a in 'ABC'] for i in range(51)]) for m in ['dev','release']]
    boots=np.random.default_rng(1415).integers(0,9,size=(5000,51,9),dtype=np.int32)
    cumulative=[]
    results=[]
    costs=[]
    series=[]
    for weight,w in [('primary',[1]*5),('printing',[1,1,1,5,1])]:
        bundles=t@np.array(w)
        medians=np.median(bundles,axis=1)
        resample=np.median(bundles[np.arange(51)[None,:,None],boots],axis=2)
        for i,r in enumerate(bundles):
            for pair in PAIRS:
                x,y=['ABC'.index(a) for a in pair]
                ratios=np.sort(r[:,y]/r[:,x])
                series.append([weight,i,pair,*np.round(medians[i,[x,y]]*1000,4),*np.round(ratios[[1,4,7]],5)])
        for freq in [1,5]:
            schedule=(np.arange(51)%freq==0)[:,None]
            deploy=medians*schedule
            for pair in PAIRS:
                x,y=['ABC'.index(a) for a in pair]
                def diff(values):return values[:,y]-values[:,x]
                runtime=-diff(deploy)
                build=diff(dev+schedule*clean)
                policy=diff(maintenance)
                span=diff(active)
                saving=runtime.sum()
                sample=((resample[:,:,x]-resample[:,:,y])*schedule.T).sum(axis=1)
                low,high=np.quantile(sample,[.025,.975])
                results.append([weight,freq,pair,*np.round([deploy[:,x].sum(),deploy[:,y].sum(),saving,
                     low,high,diff(dev).sum(),diff(schedule*clean).sum(),policy.sum(),span.sum()],6)])
                for i in range(51):
                    end=slice(i+1)
                    cumulative.append([weight,freq,pair,i,*np.round([v[end].sum() for v in [runtime,build,policy,span]],6)])
                # Elapsed proxies are deliberately not billed as human time.
                for price in [0,1,10]:
                    cost=(build+policy+price*span).sum()
                    limit=max(0,int(np.ceil(cost/saving))) if saving>0 else '-'
                    # If the two measured binaries are identical, no causal runtime credit.
                    same=all(records[i,pair[0],'release']['sha']==records[i,pair[1],'release']['sha']
                             for i in range(51) if schedule[i,0])
                    attributable=0 if same else saving
                    costs.append([weight,freq,pair,price,round(float(cost),4),limit,
                                  limit if not same else '-',round(1000*attributable-cost,4)])
    table(dest,'ratios','mix step pair baseline_ms candidate_ms second median eighth',series)
    table(dest,'comparison','mix every pair baseline_s candidate_s saving_s low high dev_extra clean_extra policy_extra elapsed_extra',results)
    table(dest,'progress','mix every pair step saving_s build_extra policy_extra elapsed_extra',cumulative)
    table(dest,'payback','mix every pair price extra_s naive_bundles attributable_bundles net_at_1000_s',costs)
if __name__=='__main__':model(D)
