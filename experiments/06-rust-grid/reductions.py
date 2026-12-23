"""Cross code placement, address and implementation on the same buffers."""
import random
import re
import subprocess
from collections import defaultdict
from statistics import median
from builds import HERE, DATA, P, run
from build import sha

NAMES = ['general','aligned','rust_words','rust_bytes','negative']
FLAGS = ['-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto','-ffunction-sections']


def command(*args):
    return run.output(*args,cwd=HERE)


def build():
    command(run.BIN/'leanc',*FLAGS,'-c',HERE.parent/'04-efficient-primitives/reduce.c','-o',P/'reduce.o')
    command('rustc','--edition=2024','--crate-type=lib','-C','opt-level=3','-C','panic=abort',
            '-C','codegen-units=1','--emit=obj,llvm-ir','--out-dir',P,'abi.rs')
    rows = []
    for place in [0,32]:
        script = P/f'layout{place}.ld'
        script.write_text('SECTIONS { .sums : {\n'+''.join(
            f' . = ALIGN(256) + {place}; KEEP(*(.text.{fn}))\n' for fn in NAMES[:4])+
            '} } INSERT BEFORE .text;\n')
        exe = P/f'sums{place}'
        command('gcc','-O3','-no-pie','harness.c',P/'reduce.o',P/'abi.o','-Wl,-T,'+str(script),'-o',exe)
        syms = command('nm','-S',exe)
        for fn in NAMES[:4]:
            addr,size = re.search(r'^(\w+) (\w+) [tT] '+fn+'$',syms,re.M).groups()
            asm = command('objdump','--no-show-raw-insn','--disassemble='+fn,exe)
            (P/f'{place}-{fn}.asm').write_text(asm)
            loops = [dest for pc,dest in re.findall(r'^\s*([\da-f]+):\s+j\w+\s+([\da-f]+)',asm,re.M)
                     if int(dest,16)<int(pc,16)]
            assert int(addr,16)%64==place and loops and 'call' not in asm
            rows.append([place,fn,addr,int(size,16),' '.join(loops),sha(exe)])
    run.save('placement','offset fn address bytes backward_targets sha256',rows)


def measure():
    rng = random.Random(606)
    jobs = [(p,n,o,u,k) for p in [0,32] for n,u in
            [(31,1),(32,8),(4095,1),(4095,8),(32771,8),(1048576,1)]
            for o in [0,8,1] for k in range(5) if not (k==1 and o or k==2 and o==1)]
    raw = []
    procs = {p:subprocess.Popen([P/f'sums{p}'],text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
             for p in [0,32]}
    try:
        for r in range(14):
            rng.shuffle(jobs)
            for p,n,o,u,k in jobs:
                proc = procs[p]
                print(n,o,u,k,file=proc.stdin,flush=True)
                actual,calls,ns,h = map(int,proc.stdout.readline().split())
                assert actual==o
                raw.append([r,p,n,o,u,NAMES[k],actual,calls,ns,h])
    finally:
        for proc in procs.values():
            proc.stdin.close()
            assert proc.wait()==0
    run.save('reductions','round place words offset reuse fn mod64 calls ns digest',raw)


def analyse():
    samples = defaultdict(list)
    with (DATA/'reductions.csv').open() as f:
        for d in run.csv.DictReader(f):
            k = tuple(d[x] for x in 'place words offset reuse fn'.split())
            assert len(samples[k])==int(d['round'])
            samples[k].append(int(d['ns'])/int(d['calls']))
    rows = []
    for key,v in sorted(samples.items()):
        rows.append([*key,median(v[5:]),*run.ratio(v[5:],samples[(*key[:-1],'general')][5:])])
    run.save('reduction-summary','place words offset reuse fn ns vs_general lo hi',rows)


if __name__=='__main__':
    if '--analyse' not in run.sys.argv:
        (DATA/'machine.txt').write_text(run.machine()+command('rustc','-Vv')+
                                      command('cargo','-Vv')+command('gcc','--version').rstrip()+'\n')
        build()
        measure()
    analyse()
