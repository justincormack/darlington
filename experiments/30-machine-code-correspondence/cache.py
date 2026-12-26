"""Check one warm admission record against the current link, code and premises."""
from bindings import *
import statistics
def once(bundle):
    t=time.perf_counter()
    for rec,ver,key,m in bundle:
        binary=sha((W/'links'/key).read_bytes())
        h=read(W/'hints'/key) if m=='hint' else None
        assert current(rec,ver,binary,digest(h))
    return time.perf_counter()-t

def measure():
    rows=[]
    for j in jobs:
        src=read(archive(j,3))['watched']['checker.py']
        version=sha(src)
        q=read(path(j,3,False))
        for m in ['blind','hint']:
            bundle=[(q[m]['rows'][k],version,k,m) for k in roles]
            once(bundle)
            obs=[once(bundle) for _ in range(11)]
            rows.append(dict(author=j,mode=m,median=statistics.median(obs),observations=obs))
    return rows

if __name__=='__main__':
    results=measure()
    if 'write' in sys.argv:write(D/'cache.json',results)
    for m in ['blind','hint']:
        times=[r['median'] for r in results if r['mode']==m]
        print(m,min(times),max(times))
