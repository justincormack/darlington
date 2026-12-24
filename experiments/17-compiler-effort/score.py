"""Prices and paired interactions. Inputs are stored as integer ns or ns per grid stream."""
from build import *
import csv,numpy as np
BASIC=['cheap','release','thin']
STATES=['clean','caller','inner']
def table(out,name,columns,rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        for row in rows:w.writerow([round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in row])
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def classify(q,lo,hi):
    if q>1.03 and lo>1:return 'less'
    if q<.97 and hi<1:return 'more'
    if lo>=.97 and hi<=1.03:return 'small'
    return 'unclear'
def contrast(before,after,indices):
    ratios=after/before
    est=np.median(ratios)
    lo,hi=np.quantile(np.median(ratios[indices],axis=1),[.025,.975])
    return [np.median(before),np.median(after),est,lo,hi,classify(est,lo,hi)]
def prior(out):
    rows=[]
    draws=np.random.default_rng(1712).integers(0,9,(10000,9))
    for app,weights in [('grid',[6,1,2,1]),('rg-first',[12,5,3])]:
        by={}
        for r in read(P.parent/'data'/(app+'.csv')):
            j=int(r['round'])
            if r['arm'] not in 'ABCD' or j<5:continue
            if app=='grid':
                cls=(0 if r['stride']=='1' else 1) if r['mode']=='scan' else (2 if r['mode']=='distinct' else 3)
                ns=int(r['total'])/int(r['reps'])
            else:
                cls=[0,0,1,2][int(r['query'])]
                ns=int(r['ns'])
            by.setdefault((r['arm'],j,cls),[]).append(ns)
        def values(a):
            return np.array([sum(w*st.mean(by[a,j,c]) for c,w in enumerate(weights))/sum(weights) for j in range(5,14)])
        a,b,c,d=map(values,'ABCD')
        rows.append([app,*contrast(b/a,d/c,draws)])
    table(out,'prior','case O_pgo improved_pgo ratio low high change',rows)
def compilation(out,profiles):
    rows=[]
    costs={}
    meta=load(D/'sources.json')
    for app in APPS:
        for p in profiles[app]:
            for v in 'OID':
                for m,idx in zip(MODES,[0,0,1,2]):
                    series=[load(dest(app,v,p,m,r)) for r in range(3)]
                    for r,x in enumerate(series):
                        assert (app,v,p,m,r)==tuple(x[k] for k in ('app','source','profile','mode','trial'))
                        assert x['tree']==meta[app]['states'][v][idx] and x['command']==cargo(app,p)
                        assert x['matches_first'] and x['sha']==series[0]['sha']
                        if m=='warm':
                            assert not x['units'] and x['sha']==load(dest(app,v,p,'clean',r))['sha']
                        else:
                            assert 'opt-level='+{'cheap':'1','middle':'2'}.get(p,'3') in x['flags']
                            assert ('lto=thin' in x['flags'])==(p=='thin')
                    walls=[x['wall_ns']/1e6 for x in series]
                    cost=st.median(walls)
                    replay=st.median(meta[app]['replay_ns'][idx::3])/1e6 if v=='D' and m!='warm' else 0
                    costs[app,v+'-'+p,m]=(cost,cost+replay)
                    rows.append([app,v,p,m,min(walls),cost,max(walls),replay,cost+replay,
                        st.median(x['cpu'] for x in series),max(x['peak_kib'] for x in series),
                        len(series[0]['units']),series[0]['text'],series[0]['size']])
    table(out,'compile','app source profile mode min_ms wall_ms max_ms replay_ms charged_ms cpu_s peak_kib units text bytes',rows)
    return costs
def matrix(app,tag,profiles):
    timing=load(D/f'{tag}-{app}-timing.json')
    checks=load(D/f'{tag}-{app}-check.json')
    truth=digest(json.dumps(checks['truth'],sort_keys=True).encode())
    for k,v in checks['binaries'].items():
        m,s,p=k.split('-')
        assert v['sha']==timing['sha'][k]==load(dest(app,s,p,m))['sha'] and v['check']==truth
    labels=[v+'-'+p for v in 'OID' for p in profiles]
    keys=sorted(set(checks['truth'])-{'extra'})
    arr={}
    ticks=[]
    for row in timing['observations']:
        m,k,j=row['mode'],row['case'],row['round']
        assert sorted(row['order'])==sorted(row['ns'])==sorted(labels)
        assert (m,k,j) not in arr
        arr[m,k,j]=row['ns']
        if j:ticks.append(row['sibling'])
    assert len(arr)==len(keys)*30
    ns=np.array([[[[arr[m,k,j][v] for v in labels] for k in keys] for j in range(1,10)] for m in STATES])
    assert np.all(ns>0)
    t=np.array(ticks)
    return ns,keys,labels,[t[:,[0,1,2,5,6,7]].sum(),t.sum()]
def geo(x,axis):return np.exp(np.mean(np.log(x),axis=axis))
def scoring(out,apps=APPS,tag='main',profiles=BASIC):
    cells=[]; summary=[]; steps=[]; indiv=[]; ticks=[]
    rng=np.random.default_rng(1731)
    for app in apps:
        ns,keys,labels,activity=matrix(app,tag,profiles)
        ticks.append([app,*activity])
        for m,obs in zip(STATES,ns):
            # Pair all alternatives on the same cases and measured round.
            times=dict(zip(labels,geo(obs,1).T))
            raw=dict(zip(labels,obs.transpose(2,0,1)))
            for k in labels:
                v,p=k.split('-')
                ratios=np.sort(times[k]/times['O-release'])
                worst=0
                for j,case in enumerate(keys):
                    x=raw[k][:,j]
                    q=np.sort(x/raw['O-release'][:,j])
                    cells.append([app,m,v,p,case,np.median(x),*q[[1,4,7]]])
                    worst=max(worst,q[4])
                summary.append([app,m,v,p,np.median(times[k]),*ratios[[1,4,7]],int(ratios[4]<=1.05),
                                int(ratios[7]<=1.05),worst])
            draws=rng.integers(0,9,(10000,9))
            steps_to_check=[('cheap','release'),('release','thin'),('cheap','thin')]
            if 'middle' in profiles:
                steps_to_check.extend([('cheap','middle'),('middle','release')])
            for v in 'ID':
                for a,b in steps_to_check:
                    if a not in profiles or b not in profiles:continue
                    names=['O-'+a,'O-'+b,v+'-'+a,v+'-'+b]
                    u,w,x,y=[times[k] for k in names]
                    # Arithmetic means identify actual total time saved on one of each job.
                    t0,t1,t2,t3=[raw[k].mean(axis=1) for k in names]
                    steps.append([app,m,v,a,b,*contrast(w/u,y/x,draws),np.median(t0-t1),np.median(t2-t3)])
                    for j,case in enumerate(keys):
                        u,w,x,y=[raw[k][:,j] for k in names]
                        indiv.append([app,m,v,a,b,case,*contrast(w/u,y/x,draws)])
    table(out,tag+'-cells','app mode source profile case median_ns second median eighth',cells)
    table(out,tag+'-target','app mode source profile geo_ns second median eighth pass strict worst',summary)
    header='app mode source start end '
    fields='orig_ratio new_ratio interaction low high change'
    table(out,tag+'-effects',header+fields+' orig_saved_ns new_saved_ns',steps)
    table(out,tag+'-detail',header+'case '+fields,indiv)
    table(out,tag+'-sibling','app busy total',ticks)
if __name__=='__main__':
    prior(D)
    if 'compile' in sys.argv:compilation(D,{a:BASIC for a in APPS})
    if 'time' in sys.argv:scoring(D)
