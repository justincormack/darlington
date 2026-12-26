"""Surrounding-code continuation, after all local checkpoints. Bills four fresh CLI sessions."""
from study import *

def launch_extra(pair):
    j,worker,c=pair
    f=D/f'{j}-{worker}.json.gz'
    if f.exists():return
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        t0=time.monotonic()
        packet(d,j,3)
        (d/'checker.py').write_text(read(archive(j,3))['watched'].get('checker.py',''))
        (d/'limit').write_text('300')
        prep=time.monotonic()-t0
        prompt=f"""Your task extends task.md. Use the existing checker.py and work only here under the same protocol and route. {routes[j[0]]} Hard deadline 300s wall. Test via python3 kit.py {worker}.0 {worker}.32 and check time with python3 left.py. ONLY consider {worker} at both placements. No need to generalise. Only checker.py retained.
First check your local coverage. If missing, charge its repair here before extending. For this one worker, extend your static argument to the whole function. Check actual instructions from work ABI entry, zero and short inputs, initialisation, loop guard and handoff, horizontal reduction, scalar cleanup to return of count in rax and sum in rdx. System V AMD64, preserve nonvolatile registers and stack. Include checked code and clear comments on why accepted instruction sequences establish results for arbitrary inputs. Explicit templates for extra regions are fine if justified. Keep the same checker.check API for local results. Add checker.whole(path,hint=None) returning JSON-serializable dict status 'ok' only for complete argument, 'unknown' plus precise limitations for partial work. No fingerprints as a substitute for semantic argument. Aim for a working submission promptly. Finish once ready."""
        c0=cpu()
        rec=session(d,f'{j}-{worker}',prompt,c,300,['checker.py'])
        rec.update(prep=prep,child_cpu=cpu()-c0)
        write(f,rec)
        print(j,worker,rec['status'],rec['elapsed'],flush=True)
if __name__=='__main__':
    assert all(archive(j,3).exists() for j in jobs)
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        list(pool.map(launch_extra,[(j,k,c) for c,(j,k) in enumerate((j,k) for j in ['T1','D1'] for k in ['packed','AD1'])]))
