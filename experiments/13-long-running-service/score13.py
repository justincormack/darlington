"""Reproduce tables from compressed client histograms and server snapshots."""
from pathlib import Path
from collections import defaultdict
from statistics import median
import numpy as np
import csv, sys, json, gzip, hashlib

D=Path(__file__).resolve().parent/'data'
KIND=['small','large','miss','set']
PAIRS=['BA','PN','NA','PB','PA']
FIELDS='p50 p95 p99 p999 lag99 wire99 max_us ontime_s complete_s late cpu_ns peak_kib idle_kib idle_buf idle_dead drain_us sibling_busy_pct'.split()

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(k):
    return json.loads((D/(k+'.json')).read_text())

def save(name,keys,rows):
    with (D/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(keys.split())
        w.writerows(rows)

def pct(h,edges):
    c=h.cumsum()
    assert c[-1]
    return list(edges[np.searchsorted(c,c[-1]*np.array([.5,.95,.99,.999]))]/1000)

def summary(r):
    n=r['rate']*r['secs']
    s=r['samples']
    d=np.subtract(s[-3]['sibling'],s[1]['sibling'])
    assert not any(v for row in s for k,v in row.items() if 'expire' in k or 'evict' in k)
    return [*r['latency'][:4],r['lag'][2],r['wire'][2],r['latency'][4],
            (n-r['late'])/r['secs'],r['completed']/r['secs'],r['late'],r['cpu_ns'],
            max(y['rss'] for y in s),s[-2]['rss'],s[-2]['session_buffer_byte'],s[-2]['item_dead_bytes'],
            r['drain_us'],100*(1-d[3]/d.sum())]

def trial(tag,a,seed,mode):
    path=D/tag/f'{seed}-{mode}-{a}'
    r=json.loads(gzip.decompress(path.with_suffix('.json.gz').read_bytes()))
    assert (r['arm'],r['mode'],r['seed'])==(a,mode,seed)
    assert r['sha']==load('build-'+a)['sha']
    assert sha(path.with_suffix('.npz'))==r['hist']
    with np.load(path.with_suffix('.npz')) as z:
        ns,h=z['ns'],z['h']
    assert np.all(h.sum(axis=(1,2))==r['rate'])
    counts=h.sum(axis=2)
    rate=r['rate']
    assert np.all(counts[:,2]==rate//10) and np.all(counts[:,3]==rate//20)
    p=r['secs']//3
    if mode=='even':
        assert counts[:,1].sum()==rate//100*p*22
    else:
        expected=np.full(r['secs'],rate//100)
        if mode=='shift':expected[p:2*p]*=20
        assert np.all(counts[:,1]==expected)
    assert r['late']==h[:,:,ns>1000000].sum()
    assert r['completed']+r['crossing'][-1]==r['secs']*rate
    return r,h,ns

def statistics(group):
    freeze=load('freeze-'+group)
    cases=defaultdict(dict)
    byclass=defaultdict(list)
    raw=[];windows=[];phases=[];recovery=[]
    series={}
    for tag,a,rate,secs,seed,mode,*workers in freeze['jobs']:
        r,h,ns=trial(tag,a,seed,mode)
        assert (r['rate'],r['secs'],r['workers'])==(rate,secs,(workers or [1])[0])
        assert r['driver']==freeze['driver'] and r['sha']==freeze['servers'][a]
        x=summary(r)
        assert seed not in cases[tag,mode,a]
        cases[tag,mode,a][seed]=x
        raw.append([tag,mode,a,seed,*np.round(x,3)])
        for kind,hist in zip(KIND,h.sum(axis=0)):
            byclass[tag,mode,a,kind].append([int(hist.sum()),*pct(hist,ns),
                int(hist[ns>1000000].sum())])
        small=[]
        for idx,second in enumerate(h):
            sample=r['samples'][idx+2]
            small.append(pct(second[0],ns)[2])
            windows.append([tag,mode,a,seed,idx,*pct(second.sum(axis=0),ns),small[-1],
                int(second[:,ns>1000000].sum()),r['p99lag'][idx],r['crossing'][idx],
                r['peak_pending'][idx],sample['session_buffer_byte'],sample['rss']])
        series[tag,mode,a,seed]=np.array(small)
        for i,hh in enumerate(np.split(h,3)):
            for kind,hist in zip(['all']+KIND,[hh.sum(axis=(0,1)),*hh.sum(axis=0)]):
                phases.append([tag,mode,a,seed,i,kind,int(hist.sum()),*pct(hist,ns),
                               int(hist[ns>1000000].sum())])
    totals=[];paired=[]
    for (tag,mode,a),runs in sorted(cases.items()):
        ys=np.array(list(runs.values()))
        if tag not in ('long','multi','duration','light90'): assert len(runs)==9
        totals.append([tag,mode,a,len(runs),*np.round(np.median(ys,axis=0),3),
                       int((ys[:,2]>100).sum()),min(ys[:,2]),max(ys[:,2]),int(ys[:,9].sum())])
        if tag=='history' and mode=='shift':
            for seed in runs:
                hot=series[tag,mode,a,seed][-3:]
                base=series[tag,'ordinary',a,seed][-3:]
                ok=hot<=base+np.maximum(5,.2*base)
                recovered=next((i+2 for i in range(2) if ok[i] and ok[i+1]),'>3')
                recovery.append([a,seed,*base,*hot,recovered])
        pairs=PAIRS if group!='refresh' else ['YB','ZP','PY','ZY','PB']
        for x,y in pairs:
            if a!=x or (tag,mode,y) not in cases:continue
            other=cases[tag,mode,y]
            assert other.keys()==runs.keys()
            for f in ('p50','p99','p999','cpu_ns','ontime_s'):
                j=FIELDS.index(f)
                q=sorted(runs[k][j]/other[k][j] for k in runs)
                paired.append([tag,mode,x,y,f,*np.round([median(q),q[1] if len(q)>1 else q[0],
                    q[-2] if len(q)>1 else q[-1]],5),sum(s<.95 for s in q),sum(s>1.05 for s in q)])
    header='tag mix arm seed '
    save(group+'-runs',header+' '.join(FIELDS),raw)
    save(group+'-score','tag mix arm n '+' '.join(FIELDS)+' p99_over100us min99 max99 total_late',totals)
    save(group+'-pairs','tag mix x y metric median lo hi below095 above105',paired)
    save(group+'-windows',header+'sec p50 p95 p99 p999 small99 late lag99_ns crossing peak_pending buffer rss',windows)
    save(group+'-phases',header+'phase class n p50 p95 p99 p999 late',phases)
    save(group+'-classes','tag mix arm class n p50 p95 p99 p999 late',
         [[*k,*np.median(v,axis=0)] for k,v in sorted(byclass.items())])
    if recovery:save('recovery','arm seed control1 control2 control3 shift1 shift2 shift3 recovered_s',recovery)

if __name__=='__main__':
    for group in sys.argv[1:]:statistics(group)
