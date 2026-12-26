"""Incremental specialisation. Explicit histories and discovery share receipt checks."""
from rules import Module, Path, digest, links, load
from copy import deepcopy
import time
import json
from construction.A.solution import solve

def history():
    e = load('corpus/east.json')
    yield 'cold', deepcopy(e)
    yield 'warm', deepcopy(e)
    e['extra'] = [['x','data',0],['s','span'],['y','hash','x','s']]
    yield 'unrelated', deepcopy(e)
    e['birch'] = e.pop('alder')
    e['slice'] = [['v','get','maple']]
    e['birch'][1][-1] = 'slice'
    yield 'move', deepcopy(e)
    e['elm'] = deepcopy(e['birch'])
    e['elm'][1] = ['b','arena',32799,0]
    yield 'twin', deepcopy(e)
    e['slice'] = [['v','arena',32799,0]]
    yield 'withdraw', deepcopy(e)
    e['elm'][1][-1] = 1
    yield 'grant', deepcopy(e)
    # Separate the workload of the pack from the update sharing its input.
    e['elm'].insert(0,['z','data',1])
    e['elm'][3][2] = 'z'
    yield 'workload', deepcopy(e)
    yield 'family', deepcopy(e)

# Intended bindings and explicit patches are independent of automatic discovery.
def patch(stage):
    w = load('data/witnesses.json')
    choices = {k:w[k] for k in ('east.alder.c','east.alder.e','east.fir.d','east.larch.d')}
    if stage >= 3:
        choices.pop('east.alder.c')
        choices.pop('east.alder.e')
        choices['east.birch.e']=['update',0,['birch.d','pine.r','pine.q']]
        if stage < 5:
            choices['east.birch.c']=['pack',0,['birch.b','slice.v','maple.w','maple.y']]
    if stage == 6:
        choices['east.elm.c']=['pack',0,['elm.b']]
    if stage == 8:
        for k in ('west.blue.d','west.green.t','west.gold.t'):
            choices[k]=w[k]
    return choices

def retained_source(code, choices):
    # Persist actual primops in the caller tree. Indirect calls specialise to direct ones.
    out = deepcopy(code)
    for k, (op,p,path) in choices.items():
        mod,f,n = k.split('.')
        row = next(r for r in out[mod][f] if r[0]==n)
        row[1:] = ['full' if op=='pack' else 'current', *row[-2:]]
    return out

def deps(body,f):
    return {f} | set().union(*(deps(body,row[2]) for row in body[f] if row[1]=='get'))

def replay(mode, versions, builds):
    cache={}
    old={}
    results=[]
    for label,program,intended in versions:
        # Transformed source is a supplied artefact, like a supplied directive.
        # Time the check, and charge the explicit edits separately.
        if mode == 'source':
            source = retained_source(program,intended)
        calls={}
        hits=misses=0
        start = time.perf_counter_ns()
        for name,body in program.items():
            for f in body:
                group = {g:body[g] for g in deps(body,f)}
                prefix=name+'.'+f+'.'
                selected = {}
                if mode in ('source','explicit'):
                    selected={k:v for k,v in intended.items() if k.startswith(prefix)}
                rows = source[name][f] if mode == 'source' else None
                stamp = digest([name,f,group,builds,selected,rows])
                if stamp in cache:
                    hits+=1
                    calls.update(cache[stamp])
                    continue
                misses+=1
                local = Module(name,group)
                if mode == 'source':
                    for ref,row in zip(body[f],rows,strict=True):
                        witness = selected.get(prefix+ref[0])
                        if witness is None:
                            assert row == ref
                        else:
                            op = {'pack':'full','update':'current'}[witness[0]]
                            assert row == [ref[0],op,*ref[-2:]]
                if mode == 'G':
                    selected = {}
                    for k in local.discover():
                        proof=local.infer(k)
                        if proof and (proof[1]==0 or proof[:2]==['pack',2]):
                            selected[k]=proof
                if mode == 'A':
                    selected=solve(name,group)
                cache[stamp]={k:local.generate(k,w,builds) for k,w in selected.items()}
                calls.update(cache[stamp])
        elapsed=(time.perf_counter_ns()-start)/1000
        expected=set(intended)
        if mode in ('source','explicit'):
            assert set(calls)==expected
        results.append(dict(stage=label,hits=hits,misses=misses,us=elapsed,
            delivered=sorted(calls),missing=sorted(expected-set(calls)),
            extra=sorted(set(calls)-expected),retired=sorted(set(old)-set(calls))))
        old=calls
    return results

if __name__ == '__main__':
    import statistics,os
    os.sched_setaffinity(0,{2})
    builds=links()
    versions=[]
    for i,(label,code) in enumerate(history()):
        program={'east':code}
        if label=='family':
            program['west']=load('corpus/west.json')
        versions.append((label,program,patch(i)))
    checks=[]
    for (_,_,prior),(label,program,expected) in zip(versions, versions[1:]):
        stale=[]
        for k,w in prior.items():
            m,f,n=k.split('.')
            if f not in program[m] or not Module(m,program[m]).check(k,w):
                stale.append(k)
        checks.append([label,stale,sorted(set(expected)-prior.keys())])
    print(checks)
    log={'checks':checks,'versions':versions,
         'sources':[retained_source(p,c) for _,p,c in versions]}
    assert checks[2][1] == ['east.alder.c','east.alder.e']
    assert checks[4][1] == ['east.birch.c']
    assert checks[5][2] == ['east.elm.c']
    assert Module('east',versions[7][1]['east']).check('east.elm.c',['pack',1,['elm.b']])
    for mode in ('source','explicit','G','A'):
        runs=[replay(mode,versions,builds) for _ in range(101)]
        series=runs[0]
        for i,item in enumerate(series):
            item['us']=[r[i]['us'] for r in runs]
            print(mode,item['stage'],item['hits'],item['misses'],
                  round(statistics.median(item['us'])),len(item['missing']),item['extra'])
        log[mode]=series
    Path('data/edits.json').write_text(json.dumps(log,indent=1)+'\n')
