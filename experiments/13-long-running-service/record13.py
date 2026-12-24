"""Compress checked client rows to per-second, per-request-class histograms."""
from run13 import *
import csv, random

# Inclusive upper bounds in nanoseconds. The final bin includes the 1 s timeout.
EDGES=np.concatenate([np.arange(0,64000,250),np.arange(64000,1000000,1000),
                      np.arange(1000000,10000000,25000),np.arange(10000000,1000000000,500000),[1000000000]])
KINDS=['small','large','miss','set']

def hist(x,secs,rate):
    rows=[]
    for row in x.reshape(secs,rate,4):
        idx=np.searchsorted(EDGES,row[:,2])
        assert idx.max()<len(EDGES)
        flat=np.bincount(row[:,0]*len(EDGES)+idx,minlength=len(EDGES)*4)
        rows.append(flat.reshape(4,-1))
    return np.array(rows,dtype='u4')

def collect(tag,a,rate,secs,seed,mode,workers=1):
    root=D/tag
    root.mkdir(exist_ok=True)
    name=f'{seed}-{mode}-{a}'
    dst=root/(name+'.json.gz')
    if dst.exists():
        r=json.loads(gzip.decompress(dst.read_bytes()))
        assert (r['sha'],r['rate'],r['secs'],r['workers'],r['driver'])==(sha(W/a),rate,secs,workers,sha(W/'replay'))
        assert r['hist']==sha(root/(name+'.npz'))
        return
    r=trial(a,rate,secs,seed,mode,4,1000,'tmp',workers=workers)
    x=np.load(W/'tmp.npy',mmap_mode='r')[rate:]
    h=hist(x,secs,rate)
    assert h.sum()==rate*secs
    assert h[:,:,EDGES>1000000].sum()==r['late']
    # Completions after the window belong to the scheduled phase.
    counts=[];lag=[];pending=[]
    slots=np.arange(rate,dtype='i8')*1000000000//rate
    for row in x.reshape(secs,rate,4):
        counts.append(int((slots+row[:,2]>=1000000000).sum()))
        lag.append(int(np.percentile(row[:,1],99)))
        pending.append(int(row[:,3].max()))
    path=root/(name+'.npz')
    np.savez_compressed(path,ns=EDGES,h=h)
    r.update(driver=sha(W/'replay'),sha=sha(W/a),hist=sha(path),crossing=counts,p99lag=lag,peak_pending=pending)
    tmp=dst.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(json.dumps(r,separators=(',',':')).encode(),mtime=0))
    tmp.rename(dst)
    (W/'tmp.npy').unlink()

if __name__=='__main__':
    tag,a,rate,secs,seed,mode,*options=sys.argv[1:]
    collect(tag,a,int(rate),int(secs),int(seed),mode,*map(int,options))
