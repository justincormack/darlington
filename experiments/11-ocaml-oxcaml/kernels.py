"""Crossed storage and result experiments, equal work for all chunk sizes."""
from tools11 import HERE, WORK, CPU, compiler, run, sha, save, read
from statistics import median
from collections import defaultdict
import hashlib
import random
import shutil
import os
import re
import subprocess as sp
import sys

STORES=[(arm,s) for arm in 'ABC' for s in ('boxed','packed','bytegrid')]+[('C','flat')]
STORES += [(a+'3',s) for a,s in STORES if a!='A']


def build(a,s):
    label=a+'-'+s
    d=WORK/('kernel-'+label)
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    text=(HERE/'kernel.ml').read_text()
    modules=['reductions']
    if a.startswith('C'):
        modules.append('raw')
        body='external box : int64_u -> int64 = "%box_int64"\n'
        start=text.index('let call a')
        for name in ['boundary','raw']:
            body+=text[start:text.index('let slot a')].replace('let call a','let '+name+' a').replace(
                '(Reductions.sum a lo chunk)',f'(box (Raw.{name} a lo chunk))')
        text=text.replace('(* EXTENSIONS *)',body).replace('(* MORE *)','; "boundary",boundary; "raw",raw')
    (d/'kernel.ml').write_text(text)
    shutil.copy(HERE/(s+'.ml'),d/'cells.ml')
    cmd=compiler("A" if a=="A" else "B") + (["-O3"] if a.endswith("3") else [])
    run(cmd+['-c','cells.ml'],d)
    dumps=[]
    for m in modules:
        for ext in ['.ml','.mli']:
            shutil.copy(HERE/(m+ext),d/(m+ext))
        run(cmd+['-c',m+'.mli'],d)
        dumps.append(run(cmd+['-dcmm','-opaque','-c',m+'.ml'],d).stderr)
    args=['-I','+unix','unix.cmxa','cells.cmx',*[m+'.cmx' for m in modules],'kernel.ml','-o']
    run(cmd+args+['kernel'],d)
    dumps.append(run(cmd+['-dcmm']+args+['inspect'],d).stderr)
    (d/'kernel.cmm').write_text('\n'.join(dumps))
    exe=d/'kernel'
    asm=run(['objdump','-d','--no-show-raw-insn',exe]).stdout
    (d/'asm').write_text(asm)
    for op in ['call','slot']+(['raw','boundary'] if 'raw' in modules else []):
        fn=re.search(r'<camlKernel(?:__|\.)'+op+r'_\w+>:(.*?)\n\n',asm,re.S).group(1)
        target='Reductions' if op in ['call','slot'] else 'Raw'
        assert 'caml'+target in fn and re.search(r'call\s+\w+ <caml_apply',fn),(label,op)
    return [label,sha(exe),sha(d/'inspect'),hashlib.sha256(b''.join(p.read_bytes() for p in sorted(d.glob('*.ml*')))).hexdigest()]


def measure(stores):
    os.sched_setaffinity(0,{CPU})
    clients={}
    jobs=[]
    for arm,s in stores:
        label=arm+'-'+s
        clients[label]=sp.Popen([WORK/('kernel-'+label)/'kernel'],text=True,
                                stdin=sp.PIPE,stdout=sp.PIPE)
        for op in ['direct','write','call','slot','fused']+(['boundary','raw'] if arm.startswith('C') else []):
            for chunk in ([32768] if op in ['direct','write'] else [32768,512,8]):
                jobs.append((label,op,chunk))
    from measure11 import bench
    before=bench.cpu()
    rng=random.Random(1102)
    rows=[]
    for r in range(14):
        rng.shuffle(jobs)
        for label,op,chunk in jobs:
            p=clients[label]
            p.stdin.write(f'{op} {chunk}\n')
            p.stdin.flush()
            ns,words,h=p.stdout.readline().split()
            rows.append([label,op,32768//chunk,r,ns,words,h])
    for p in clients.values():
        p.stdin.close()
        assert p.wait()==0
    save('kernel-cpu','core ticks idle',[(k,sum(v)-sum(before[k]),v[3]-before[k][3]) for k,v in bench.cpu().items()])
    save('kernels','label op calls round ns words digest',rows)


def analyse():
    groups=defaultdict(list)
    for r in read('kernels'):
        result=-16 if r['op']=='write' else -32*32768*32771//2
        assert int(r['digest'])==result%(1<<64)
        g=groups[r['label'],r['op'],int(r['calls'])]
        assert len(g)==int(r['round'])
        g.append((int(r['ns'])/32,float(r['words'])))
    rows=[]
    for k,g in sorted(groups.items()):
        assert len(g)==14
        ns,words=zip(*g[5:])
        rows.append([*k,round(median(ns),1),median(words),min(words),max(words)])
    save('kernel-summary','label op calls ns words min max',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        save('kernel-build','label binary inspect sources',[build(*v) for v in STORES])
        measure(STORES)
    analyse()
