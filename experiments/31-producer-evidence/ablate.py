"""Fresh Z3 process per diagnostic per input. Neither old results nor proof caches are consulted."""
from score import *
def inputs():
    for f in ('first','second'):
        for k,m in index(f+'.json.gz').items():
            for mode in ['full','none','counter','carry','cleanup','other']:
                facts=[] if mode=='none' else [{a:b for a,b in h.items() if a!=mode} for h in logical(k)]
                yield (k,mode,'facts',facts)
            # Omit the individual physical relation, with no inference fallback.
            for r in ('B','D'):
                v=m[r]
                if not v['ok']:continue
                h=v['headers']
                for a,t in h.items():
                    for reg,e in t['regs'].items():
                        if e=='sum':continue
                        c=copy.deepcopy(h)
                        del c[a]['regs'][reg]
                        yield (k,r+'-'+a+'-'+reg,'map',c)
def run(job):
    k,label,mode,h=job
    out=pair(k,mode,h)
    return [k,label,out]
if __name__=='__main__':
    import multiprocessing as mp
    with mp.get_context('spawn').Pool(4,maxtasksperchild=1) as pool:
        results=pool.map(run,list(inputs()),chunksize=1)
    cli.write(D/'ablate.json.gz',results)
