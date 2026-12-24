"""Supplement at the frozen borderline epoch. Include class selection in the caller clock."""
from timed import *
def run_batch(step,keys,policy):
    start=time.perf_counter_ns()
    for key in keys:
        mode=('F' if key.endswith('/large') else 'R') if policy=='job' else policy
        a,flag=MODES[mode]
        search(binary(step,a),flag,key)
    return time.perf_counter_ns()-start
def trial():
    verify()
    rng=random.Random(1680)
    modes=['R','M','F','job']
    epoch=load(D/'schedule.json')[8]
    assert epoch['large']==80 and epoch['step']==15
    rows=[]
    keys=[h+'/'+k for h in ['hold1','hold2'] for k in ['small']*2+['large']*8]
    for k in sorted(set(keys)):
        for a,flag in MODES.values():search(binary(15,a),flag,k,True)
    for j in range(10):
        rng.shuffle(keys)
        order=rng.sample(modes,len(modes))
        t=sibling()
        ns={m:run_batch(15,keys,m) for m in order}
        rows.append(dict(keys=keys.copy(),order=order,ns=ns,sibling=[x-y for x,y in zip(sibling(),t)]))
    dump(D/'mixed.json',dict(step=15,epoch=8,hashes={a:sha(binary(15,a)) for a in 'RM'},rounds=rows))
    for m in modes:
        print(m,st.median(r['ns'][m] for r in rows[1:])/1e6,st.median(r['ns'][m]/r['ns']['R'] for r in rows[1:]))
if __name__=='__main__':trial()
