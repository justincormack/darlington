"""Reserved estimates. Repeated epochs reuse a release's observed times and bootstrap draw."""
from eager_git import *
import numpy as np,math
def runtime(out,cost):
    timing=load(D/'timings.json')
    seq=choose()
    rng=np.random.default_rng(1630)
    cells=[]
    times={}
    for r in timing['cells']:
        i,k=r['step'],r['key']
        assert all(r['out'][m]==load(D/'inputs.json')[k]['output'] for m in MODES)
        assert len(r['rounds'])==10
        for rd in r['rounds']:assert sorted(rd['order'])==sorted(rd['ns'])==sorted(MODES)
        ns=np.array([[rd['ns'][m] for m in MODES] for rd in r['rounds'][1:]])/1e9
        assert ns.shape==(9,3) and np.all(ns>0)
        b=np.median(ns[rng.integers(0,9,(5000,9))],axis=1)
        samples=np.vstack((np.median(ns,axis=0),b))
        for j,m in enumerate(MODES):
            times[i,k,m]=samples[:,j]
            ratios=np.sort(ns[:,j]/ns[:,0])
            cells.append([i,k,m,1000*samples[0,j],*ratios[[1,4,7]]])
    table(out,'cells','step key mode median_ms second median eighth',sorted(cells))
    work={k:[] for k in ['R','M','F','source','flag','job','best_source','best_flag']}
    epochs=[]
    for row in seq:
        i=row['step']
        p=row['large']/100
        def mean(k,m):return (times[i,'hold1/'+k,m]+times[i,'hold2/'+k,m])/2
        def run(s,l):return (1-p)*mean('small',s)+p*mean('large',l)
        cur={m:run(m,m) for m in MODES}
        cur['source']=cur[row['choice']]
        cur['flag']=cur['F'] if row['choice']=='M' else cur['R']
        cur['job']=run('R','F')
        # Choose hindsight comparator from point estimates, keep fixed for resampling.
        for label,m in [('best_source','M'),('best_flag','F')]:
            cur[label]=min([cur['R'],cur[m]],key=lambda v:v[0])
        for name in work:work[name].append(cur[name])
        epochs.append([row['epoch'],i,row['large'],row['choice'],row['predicted'],
                       *[cur[k][0]*1000 for k in work],cur['M'][0]/cur['R'][0],cur['F'][0]/cur['R'][0]])
    table(out,'epochs','epoch step large choice prediction '+' '.join(k+'_ms' for k in work)+' M_over_R F_over_R',epochs)
    summed={k:np.sum(v,axis=0) for k,v in work.items()}
    summary=[]
    for k,x in summed.items():
        base=summed['R']
        saved=base-x
        summary.append([k,x[0],saved[0],100*saved[0]/base[0],*np.quantile(saved[1:],[.025,.975])])
    table(out,'benefit','method seconds saved_s pct low_s high_s',summary)
    setup=sum(sum(rd.values()) for k in load(D/'pilot.json')['classes'].values() for rd in k['rounds'])/1e9
    budgets=[]
    groups={'B':'source','C':'source','L':'source','G':'source','D':'flag'}
    for p,k in groups.items():
        extra=cost[p]-cost['A']
        win=summed['R'][0]-summed[k][0]
        def crossover(c):return math.ceil(c/win) if win>0 else '-'
        budgets.append([p,extra,win,crossover(extra),setup,crossover(extra+setup),
                        *[n*win-extra for n in [100,1000,10000]]])
    table(out,'payback','policy extra_s saved_s jobs pilot_s with_pilot net100 net1000 net10000',budgets)
    mixed=load(D/'mixed.json')
    checks=[]
    for m in ['R','M','F','job']:
        pairs=np.array([[row['ns'][k] for k in ['R',m]] for row in mixed['rounds'][1:]])
        ratios=np.sort(pairs[:,1]/pairs[:,0])
        checks.append([m,np.median(pairs[:,1])/1e6,*ratios[[1,4,7]],int(sum(ratios<1))])
    table(out,'batch','mode median_ms second median eighth wins',checks)
    if out==D:
        for k,v in [('source','flag'),('flag','job')]:
            delta=summed[k]-summed[v]
            print(k,v,delta[0],np.quantile(delta[1:],[.025,.975]))
        for rows in [[rd for c in timing['cells'] for rd in c['rounds'][1:]],mixed['rounds'][1:]]:
            ticks=np.array([rd['sibling'] for rd in rows])
            print('active',ticks[:,[0,1,2,5,6,7]].sum(),ticks.sum())
def score(out):
    costs=account(out)
    costs['G']=summarize(out)[3]
    runtime(out,costs)
if __name__=='__main__':score(D)
