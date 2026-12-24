"""Evaluate sealed decisions on both reserve pairs. One timing for each unique delivery."""
from switch import *
def sibling():
    return list(map(int,next(s for s in Path('/proc/stat').read_text().splitlines() if s.startswith('cpu12 ')).split()[1:9]))
def measure():
    assert choose()==load(D/'schedule.json')
    assert all((D/'runs'/f'{r}.json').exists() for r in range(N))
    verify()
    rng=random.Random(1698)
    observations=[]
    hashes={}
    for i in STEPS:
        for a in 'RM':
            hashes[f'{i}-{a}']=sha(binary(i,a))
            assert hashes[f'{i}-{a}']==load(record(i,a))['sha']
    cells=[(i,h+'/'+k) for i in STEPS for h in ['hold1','hold2'] for k in ['small','large']]
    for i,key in rng.sample(cells,len(cells)):
        for _ in range(120):
            if float(Path('/proc/pressure/cpu').read_text().split()[1].split('=')[1])<2:break
            time.sleep(1)
        else:raise RuntimeError('CPU contention')
        jobs={m:(binary(i,a),flag,key) for m,(a,flag) in MODES.items()}
        out={m:search(*v,check=True) for m,v in jobs.items()}
        rounds=[]
        for j in range(10):
            order=rng.sample(list(MODES),3)
            t=sibling()
            ns={m:search(*jobs[m]) for m in order}
            rounds.append(dict(ns=ns,order=order,sibling=[x-y for x,y in zip(sibling(),t)]))
        observations.append(dict(step=i,key=key,rounds=rounds,out=out))
    dump(D/'timings.json',dict(hashes=hashes,cells=observations))
    verify()
if __name__=='__main__':measure()
