"""Price regeneration on the current host separately from agent elapsed time."""
from packets import *
import tempfile

def effort():
    info={}
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        for g in 'ABCD':
            folder=Path(tmp)/g
            start=time.perf_counter_ns()
            fill(folder,'sparse',g)
            ns=time.perf_counter_ns()-start
            files=[f for f in folder.rglob('*') if f.is_file()]
            info[g]=dict(bytes=sum(f.stat().st_size for f in files),files=len(files),
                         lines=sum(len(f.read_text().splitlines()) for f in files),copy_ns=ns)
        trials=[]
        for j in range(3):
            src=Path(tmp)/str(j)
            proof(src)
            pair=[]
            for _ in range(2):
                start=time.perf_counter_ns()
                res=sp.run(['lake','build','Updates'],cwd=src,text=True,capture_output=True,check=True)
                pair.append(time.perf_counter_ns()-start)
                assert 'sorryAx' not in res.stdout and 'warning:' not in res.stdout
            trials.append(pair)
        info['proof_ns']=trials
        exe=Path(tmp)/'pilot'
        costs=[]
        for _ in range(3):
            start=time.perf_counter_ns()
            sp.run(['rustc','+1.99.1','--edition=2024','-O','pilot.rs','-o',exe],check=True)
            mid=time.perf_counter_ns()
            sp.run(['taskset','-c','4',exe],stdout=sp.DEVNULL,check=True)
            costs.append([mid-start,time.perf_counter_ns()-mid])
        info['pilot_ns']=costs
    save(D/'effort.json',info)
if __name__=='__main__':effort()
