"""Diagnose the failed public time budget without changing any scored result."""
from build import *
def timed(pair):
    j,(key,pad)=pair
    f=BUILD/key/f'{pad}.so'
    start=time.perf_counter()
    cmd=['taskset','-c',str(2+j),str(W/'native/caller'),'test','B','_',str(f),*map(str,range(330031,330036))]
    try:
        r=subprocess.run(cmd,timeout=135,capture_output=True,text=True)
        status,out=r.returncode,r.stdout
    except subprocess.TimeoutExpired:status,out='timeout',''
    return dict(key=key,pad=pad,status=status,output=out,s=round(time.perf_counter()-start,3),sha=hashfile(f))
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with cf.ThreadPoolExecutor(4) as pool:
        cli.table(D/'long-guard.csv',pool.map(timed,enumerate((k,p) for k in ['BHbaseM0','BHbaseM3'] for p in [0,32])))
