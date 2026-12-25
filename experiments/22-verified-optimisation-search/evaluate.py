"""Build secondary placements for nominees and measure the entire observed pool."""
import gzip
import statistics as st
import random
import sys
from tempfile import TemporaryDirectory

from reserve import *
from choices import nominations, selected, put
from measure import CPU, SIBLING, sibling

ORDER=223187


def compress(name,data):
    (DATA/(name+'.json.gz')).write_bytes(gzip.compress(json.dumps(data,ensure_ascii=False).encode(),mtime=0))


def packed(name):
    return json.loads(gzip.decompress((DATA/(name+'.json.gz')).read_bytes()))


def label(k,i):
    return f'{k}-{i}'


def capacity_probe(d,expected):
    # An independent harness. No measured binary contains this logging call.
    src=(d/'Main.c').read_text()
    src='extern int dprintf(int, const char *, ...);\n'+src
    def inserted(m):
        a='lean_ctor_get('+m[1]+',0)'
        return m[0]+f'\ndprintf(2, "%zu %zu\\n", lean_array_size({a}), lean_array_capacity({a}));'
    src,n=re.subn(r'(\w+) = l_target\([^;]+;',inserted,src)
    assert n==1
    with TemporaryDirectory(dir=d) as tmp:
        folder=Path(tmp)
        (folder/'Probe.c').write_text(src)
        run(folder,['leanc','-O3',str(OUT/'inputs/compact/Spec.o'),str(d/'Solution.o'),'Probe.c','-o','probe'])
        p=run(folder,['./probe',str(RESERVE[0])])[0]
    assert RESERVE[0]%10==0
    assert [int(l.split()[1]) for l in p.stdout.splitlines()]==expected
    pairs=[tuple(map(int,l.split())) for l in p.stderr.splitlines()]
    assert len(pairs)==800 and all(0<=a<=b for a,b in pairs)
    out=[]
    start=0
    for length in [4]*8+[384,384]:
        group=pairs[start:start+length]
        out.append(dict(n=length,live=sum(r[0] for r in group),slots=sum(r[1] for r in group)))
        start+=length
    return out


def task_of(k):
    return k if k in TASKS else k[2:]


def place(pair):
    k,i=pair
    task=task_of(k)
    d=path_for(k,i)
    builds=[metadata(k)[str(i)]['linked']]+[link(d,task,p) for p in PADS[1:]]
    syms=builds[0]['symbols']
    # Follow the largest linked function defined by Solution, and record every symbol.
    sym=max(syms,key=lambda name:syms[name]['size'])
    aligned=[b['symbols'][sym] for b in builds]
    stable=len({v['size'] for v in aligned})==1
    counts=len({v['start']%64 for v in aligned})
    probe=None
    if task=='compact':
        sums=json.loads((DATA/'study.json').read_text())['sums']['compact']['reserve']
        probe=capacity_probe(d,sums[str(RESERVE[0])])
    return label(k,i),dict(task=task,worker=sym,stable=stable,positions=counts,builds=builds,capacity=probe)


def placements():
    noms=nominations()
    put('choices',noms,True)
    pairs=selected(noms)+[(k,1) for k in TASKS]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        meta=dict(pool.map(place,pairs))
    compress('placements',meta)
    print('Placement check',len(meta),'entries, incomplete:',
          [k for k,v in meta.items() if not v['stable'] or v['positions']<4],flush=True)


def expensive(k,i):
    a=read(k)['attempts'][int(i)-1]
    return st.median(sum(ns) for ns in a['timings'][1:])>1_000_000_000


def cases():
    meta=packed('placements')
    rows=[]
    for k in [*TASKS,*ids()]:
        task=task_of(k)
        for i,g in metadata(k).items():
            name=label(k,i)
            entries=meta[name]['builds'] if name in meta else [g['linked']]
            for pad,b in zip(PADS,entries):
                binary=OUT/name/('bench'+(str(pad) if pad else ''))
                assert digest(binary.read_bytes())==b['bench'],(name,pad)
                if k not in TASKS and (name in meta or not expensive(k,i)):
                    rows.append((name,task,pad))
    return rows


def execute(key,pad,seed,expected):
    args=['./bench'+(str(pad) if pad else ''),str(seed)]
    if seed==0:args.append('small')
    p,_=run(OUT/key,args)
    assert not p.stderr,(key,p.stderr[:300])
    v=sorted(tuple(map(int,line.split())) for line in p.stdout.splitlines())
    assert [(i,z) for i,z,_ in v]==list(enumerate(expected)),(key,pad,seed)
    return [t for _,_,t in v]


def evaluate():
    os.sched_setaffinity(0,{CPU})
    start=time.monotonic()
    plan=json.loads((DATA/'study.json').read_text())
    rng=random.Random(ORDER)
    jobs=cases()
    print(len(jobs),'candidate/placement pairs',flush=True)
    for name,task,pad in jobs:
        execute(name,pad,0,plan['sums'][task]['reserve']['0'])
    rows=[]
    for j,seed in enumerate(RESERVE):
        for name,task,pad in rng.sample(jobs,len(jobs)):
            base=task+'-1'
            order=rng.sample([name,base],2)
            before=sibling()
            ns={key:execute(key,pad,seed,plan['sums'][task]['reserve'][str(seed)]) for key in order}
            ticks=[b-a for a,b in zip(before,sibling())]
            rows.append(dict(id=name,base=base,pad=pad,rep=j,order=order,ns=ns,sibling=ticks))
        print(time.strftime('%T'),'round',j,'elapsed',round(time.monotonic()-start,1),flush=True)
    compress('reserve',dict(seeds=RESERVE,cpu=CPU,sibling=SIBLING,shuffle=ORDER,
                            elapsed=time.monotonic()-start,rounds=rows))


if __name__=='__main__':
    if 'place' in sys.argv:placements()
    if 'time' in sys.argv:evaluate()
