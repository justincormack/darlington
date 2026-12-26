"""Optional process pool for independent test processes only."""
from concurrent.futures import ProcessPoolExecutor
import os
import resource
import time


def check_pair(test,task,k,paths,seeds,cpu):
    os.sched_setaffinity(0,{cpu})
    rows={p:test(task,path,seeds) for p,path in paths.items()}
    return k,rows,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss


def guards(test,task,keys,path,pads,seeds):
    start=time.monotonic()
    cpus=[0,1,2,3]
    rows={}
    peak=0
    with ProcessPoolExecutor(max_workers=len(cpus)) as pool:
        jobs=[pool.submit(check_pair,test,task,k,{str(p):path(k,p) for p in pads},
                          seeds,cpus[i%len(cpus)]) for i,k in enumerate(keys)]
        for job in jobs:
            k,rows[k],child_peak=job.result()
            peak=max(peak,child_peak)
    return rows,dict(cpus=cpus,seconds=time.monotonic()-start,peak_kib=peak)
