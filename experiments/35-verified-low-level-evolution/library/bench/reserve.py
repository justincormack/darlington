"""Private evaluation. Run in bench after nominations have been frozen."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import resource
import subprocess
import time

from oracle import N, workload
from run import build, measure

REGIMES = {'initial': (350000, 3*N//4), 'shifted': (351000, N//8)}
REPEAT = 2048
SHUFFLE = 350410


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def executable(path):
    funcs = {}
    for line in subprocess.check_output(['nm', '-S', path], text=True).splitlines():
        tokens = line.split()
        if len(tokens)==4 and tokens[3] in ('vlen','vcmp','vadd','vsub','vmul','vmadd','poly','client'):
            addr,size,_,name = tokens
            funcs[name] = [int(addr,16), int(size,16)]
    return dict(sha256=digest(path), symbols=funcs)


def compile_one(src, dest):
    build(src, dest)
    exes = [executable(dest/f'bench{shift}') for shift in (0,32)]
    left,right = [e['symbols'] for e in exes]
    if (right['poly'][0]-left['poly'][0])%64 != 32:
        raise ValueError(f'placement failed for {src}')
    return dict(source=str(src), sha256=digest(src), obj=digest(dest/'worker.o'),
                bench0=exes[0], bench32=exes[1])


def sibling_ticks(sibling):
    for line in Path('/proc/stat').read_text().splitlines():
        if line.startswith(f'cpu{sibling} '):
            ticks = list(map(int,line.split()[1:9]))
            return sum(ticks)-ticks[3]-ticks[4]
    raise ValueError('missing SMT sibling')


def counters(path, data):
    # Differential counts remove most of the process startup, checks and warmup.
    for repeat in (1,REPEAT+1):
        proc = subprocess.run(['perf','stat','-x,','-e','instructions:u,cycles:u',
                               path,str(repeat),'0'], input=data, capture_output=True,
                              timeout=30)
        if proc.returncode:
            raise RuntimeError(proc.stderr)
        counts = [int(line.split(',')[0]) for line in proc.stderr.decode().splitlines()
                  if line and line[0].isdigit()]
        if len(counts)!=2:
            raise RuntimeError(proc.stderr)
        yield counts


def cpu_seconds():
    return sum(r.ru_utime+r.ru_stime for r in
               [resource.getrusage(i) for i in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cpu',type=int,default=6)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--name',required=True)
    parser.add_argument('src',type=Path,nargs='+')
    a=parser.parse_args()
    start=time.time()
    cpu=Path(f'/sys/devices/system/cpu/cpu{a.cpu}')
    sibling, = set(map(int,(cpu/'topology/thread_siblings_list').read_text().split(','))) - {a.cpu}
    os.sched_setaffinity(0,{a.cpu})
    info = dict(start=start, cpu=a.cpu, sibling=sibling, ticks=os.sysconf('SC_CLK_TCK'),
                kernel=platform.release(), python=platform.python_version(), shuffle=SHUFFLE,
                repeat=REPEAT, n=N, diagnostics_repeat=64, warmup=16, out=str(a.out),
                compiler={cc:subprocess.check_output([cc,'--version'],text=True).splitlines()[0]
                          for cc in ('gcc','ld','rustc','perf')},
                harness={f:digest(Path(f)) for f in ('adapter.c','api.h','pad.S','driver.c',
                                                     'run.py','oracle.py','reserve.py')})
    binaries = [a.out/str(i) for i in range(len(a.src))]
    info['builds']=[compile_one(src,d) for src,d in zip(a.src,binaries)]
    paths={str(i):d for i,d in enumerate(binaries)}
    paths['control']=binaries[0]
    rng=random.Random(SHUFFLE)
    blocks=[(block,regime,shift) for block in range(1,10)
            for regime in REGIMES for shift in (0,32)]
    rng.shuffle(blocks)
    with open(a.name+'.csv','x') as f:
        writer=csv.writer(f)
        writer.writerow(['block','regime','shift','seed','id','sibling_busy_ticks','full_ns',
                         'vlen_ns','vcmp_ns','vadd_ns','vsub_ns','vmul_ns','poly_ns',
                         'vmadd_ns','cap0_ns','invalid_ns'])
        for block,regime,shift in blocks:
            base,small=REGIMES[regime]
            seed=base+block
            data=workload(seed,small)
            for key in rng.sample(list(paths),len(paths)):
                path=paths[key]/f'bench{shift}'
                before=sibling_ticks(sibling)
                times=measure(path,data,REPEAT,diagnostics=True)
                busy=sibling_ticks(sibling)-before
                values=list(times.values())
                if len(values)==9:
                    values.insert(7,None)
                writer.writerow([block,regime,shift,seed,key,busy,*values])
            f.flush()
    info['perf']={}
    for regime,(base,small) in REGIMES.items():
        data=workload(base+1,small)
        info['perf'][regime]=[[list(counters(binary/f'bench{shift}',data)) for shift in (0,32)]
                              for binary in binaries]
    info.update(stop=time.time(),cpu_seconds=cpu_seconds())
    Path(a.name+'.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    main()
