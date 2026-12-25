from common import *
def build(t):
    d=W/'bench'/t
    d.mkdir(exist_ok=True,parents=True)
    s='\n'.join((E/t/(f+'.lean')).read_text().replace('import Task','') for f in ['Task','Steps','Run'])
    s+="""
def main (args : List String) : IO Unit := do
  if args == [] then IO.println (← check)
  else IO.println (workload (args.head? == some "fast") args[1]!.toNat!)
"""
    (d/'Main.lean').write_text(s)
    for cmd in (['lean','-j2','-c','main.c','Main.lean'],['leanc','-O3','main.c','-o','bench']):
        sp.run(cmd,cwd=d,check=True,env=dict(os.environ,ELAN_TOOLCHAIN=(E.parents[1]/'lean-toolchain').read_text().strip()))
    n=int(sp.check_output([d/'bench']))
    print(t,n,flush=True)
    return dict(cases=n,files=hashes(d))
def bench():
    import statistics as st
    data={t:build(t) for t in tasks}
    rng=random.Random(2001)
    os.sched_setaffinity(0,{4})
    for t,row in data.items():
        rows=[]
        for j in range(10):
            times={}
            sums=set()
            for mode in rng.sample(['fast','ref'],2):
                start=time.perf_counter_ns()
                sums.add(int(sp.check_output([W/'bench'/t/'bench',mode,str(100+j)])))
                times[mode]=time.perf_counter_ns()-start
            assert len(sums)==1
            rows.append(dict(ns=times,order=list(times),checksum=sums.pop()))
        row['rounds']=rows
        print(t,st.median(r['ns']['fast']/r['ns']['ref'] for r in rows[1:]))
    save(D/'benchmark.json',data)
if __name__=='__main__':bench()
