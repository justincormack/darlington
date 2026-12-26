"""Run from this directory on a rebuilt pair of links. No reserve timing access."""
from rules import Module, MAIN, links, load, digest
import time, statistics, json, os, subprocess, tempfile

def timed(fn, repeats=100):
    def one():
        start = time.perf_counter_ns()
        for _ in range(repeats):
            fn()
        return (time.perf_counter_ns()-start)/repeats/1000
    return [round(one(),3) for _ in range(9)]

def pipeline(mods, supplied, named):
    # Materialise nominations before witness access.
    sites = named if named is not None else [k for m in mods.values() for k in m.discover()]
    out = []
    for k in sites:
        m = mods[k.split('.')[0]]
        w = supplied.get(k) if supplied is not None else m.infer(k)
        if w:
            out.append(m.generate(k,w,builds))
    return sites,out

def faults():
    import copy
    k = 'east.alder.c'
    valid = witnesses[k]
    m = mods['east']
    tests = {'wrong-site': not m.check('east.alder.e',valid),
             'wrong-profile': not m.check(k,['pack',1,valid[2]]),
             'truncated': not m.check(k,['pack',0,valid[2][:-1]]),
             'wrong-table': not m.check(k,['update',0,valid[2]])}
    for name,idx,value in [('extent',2,32802),('permission',3,0)]:
        code = copy.deepcopy(m.code)
        code['maple'][0][idx] = value
        tests[name] = not Module('east',code).check(k,valid)
    expected = m.generate(k, valid, builds)
    stale = m.generate(k,valid,dict(builds, lib='replacement'))
    def verify(output):
        return output == [m.generate(k, valid, builds)]
    assert verify([expected])
    tests['link'] = not verify([stale])
    tests['worker'] = not verify([[k,['runA',0,0],expected[2]]])
    tests['omitted'] = not verify([])
    tests['schedule'] = not mods['dev'].check('dev.merge.c',['update',0,['merge.a']])
    tests['external'] = not mods['edges'].check('edges.w3.d',['pack',0,['w3.c','w3.a']])
    assert all(tests.values())
    return tests

def control():
    with tempfile.TemporaryDirectory() as d:
        path = d+'/i.s'
        src = '#[no_mangle] pub fn identity(x:u64)->u64 { x.wrapping_add(0) }'
        subprocess.run(['rustc','--crate-type=lib','-O','--emit=asm','-o',path,'-'],
                       input=src.encode(),check=True)
        return [src,open(path).read().split('identity:')[1].split('.Lfunc_end')[0]]

if __name__ == '__main__':
    os.sched_setaffinity(0,{2})
    builds = links()
    assert len(builds)==4
    truth = load('data/truth.json')
    witnesses = load('data/witnesses.json')
    witnesses.update({'dev.divide.c':['pack',0,['divide.a']],
                      'dev.scale.c':['update',0,['scale.a']]})
    mods = {n:Module(n) for n in MAIN+['dev','edges']}
    ordered = list(truth)
    nominated = [k for m in mods.values() for k in m.discover()]
    def mod(k):
        return mods[k.split('.')[0]]
    yes = {k for k in truth if truth[k][-1]=='yes'}
    assert yes == set(witnesses)
    rec = {}
    for k in ordered:
        inf = mod(k).infer(k)
        supplied = witnesses.get(k)
        if inf:
            assert inf == supplied
        if supplied:
            assert supplied[:2] == truth[k][:2] and mod(k).check(k,supplied)
        rec[k] = [k in nominated, supplied, inf]
    stages = {
        'disabled': lambda: list(mods.values()),
        'traversal': lambda: sum(1 for m in mods.values() for body in m.code.values() for _ in body),
        'index': lambda: [Module(m.name,m.code) for m in mods.values()],
        'match': lambda: [k for m in mods.values() for k in m.discover()],
        'lookup': lambda: [witnesses.get(k) for k in ordered],
        'infer': lambda: [mod(k).infer(k) for k in ordered],
        'check18': lambda: [mod(k).check(k,witnesses[k]) for k in ordered if k in yes],
        'bind18': lambda: pipeline(mods,witnesses,ordered),
        'infer_bind': lambda: pipeline(mods,None,ordered)}
    data = dict(links=builds, stages={s:timed(fn) for s,fn in stages.items()},
                nominations=nominated, replay=rec, controls=faults(), identity=control())
    data['routes']={}
    live = {n:mods[n] for n in MAIN}
    names = load('data/locations.json')
    for route,ws,sites in [('K',witnesses,names),('M',witnesses,None),
                           ('P',None,names),('G',None,None)]:
        fn = lambda: pipeline(live,ws,sites)
        loc, out = fn()
        assert all(k in yes for k,_,_ in out)
        data['routes'][route] = dict(nominations=loc, outputs=out, us=timed(fn))
        print(route,len(loc),len(out),statistics.median(data['routes'][route]['us']))
    data['scale']=[]
    for size in [16,64,256]:
        for density in (0,1,16):
            cases={}
            named=[]
            for i in range(size):
                n='m'+str(i)
                match = i%16 < density
                if match:
                    named.append(n+'.scale.c')
                cases[n]=Module(n,{'scale':mods['dev'].code['scale' if match else 'load']})
            for route,sites in [('P',named),('G',None)]:
                data['scale'].append([route,size,len(named),
                    timed(lambda: pipeline(cases,None,sites),10)])
    print({s:statistics.median(v) for s,v in data['stages'].items()},data['identity'])
    open('data/replay.json','w').write(json.dumps(data,indent=1)+'\n')
