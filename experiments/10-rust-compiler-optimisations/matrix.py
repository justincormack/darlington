"""Single-service builds as in 09 B. Run from this directory."""
import csv
import hashlib
import os
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'09-rust-evolution'))
import compile_grid as grid
from compile_grid import bench, sha, output
from study import packets, expected
WORK = grid.ROOT/'.lake/rust10'
WORK.mkdir(exist_ok=True)
DATA = bench.run.DATA = HERE/'data'
PROFILES = ['0','1','2','3','s','release','novec']


def source(d, variant):
    grid.source(d,'b','borrowed')
    if variant != 'base':
        from variants import change
        change(d,variant)


def args(p):
    return grid.cargo('3' if p in ['novec','both'] else p,stage='b')


def build(variant,p,pad=None):
    label = variant+'-'+p+('' if pad is None else f'-{pad}')
    d = WORK/label
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    source(d,variant)
    flags = '-Cno-vectorize-loops' if p=='novec' else ''
    if p=='both':
        flags='-Cno-vectorize-loops -Cno-vectorize-slp'
    cmd = args(p)
    if pad is not None:
        cmd[1]='rustc'
        cmd += ['--bin','activity-grid','--','-C','link-arg=-Wl,--build-id=0x'+'10'*pad]

    def compile(extra=''):
        res = sp.run(cmd,cwd=d,env={**os.environ,'RUSTFLAGS':(flags+' '+extra).strip()},
                     text=True,capture_output=True)
        if res.returncode:
            raise RuntimeError(res.stderr[-3000:])
        return res.stderr

    log = compile()
    cmds = [s[s.index(' --crate-name'):].replace(str(d),'<crate>').rstrip('`').strip()
            for s in log.splitlines() if ' --crate-name activity_grid ' in s]
    assert len(cmds)==2
    app = d/'target/release/activity-grid'
    exe = d/'grid'
    shutil.copy(app,exe)
    bench.RUST=exe
    for line in bench.CORPUS.read_text().splitlines():
        c=json.loads(line)
        trace,_=bench.rust('borrowed','direct',c['caller'],c['w'],c['q'],c['left'],
                           ('\n'.join(c['wire'])+'\n').encode(),'test')
        assert trace==c['expected']
    text = re.search(r'^\.text\s+(\d+)', output('size','-A',exe), re.M)[1]
    (d/'asm').write_text(output('objdump','-Cd','--no-show-raw-insn',exe))
    files = sorted((d/'src').glob('*.rs'))
    src = hashlib.sha256(b''.join(f.name.encode()+f.read_bytes() for f in files)).hexdigest()
    row = [label,src,sha(exe),text]
    if pad is None:
        compile('--emit=llvm-ir,mir')
        row.append(sha(app))
        if sha(app)!=sha(exe):
            (d/'emitted-asm').write_text(output('objdump','-Cd','--no-show-raw-insn',app))
        for ext in ['ll','mir']:
            parts = sorted((app.parent/'deps').glob('*.'+ext))
            assert parts
            out = d/('grid.'+ext)
            out.write_bytes(b'\n'.join(f.read_bytes() for f in parts))
            row.append(sha(out))
        if p in ['3','s'] and variant=='base':
            log = compile('-Cremark=loop-vectorize -Cdebuginfo=1')
            (DATA/f'remarks-{p}.txt').write_text('\n'.join(
                s.replace(str(d),'<crate>') for s in log.splitlines() if 'loop-vectorize (' in s and ('(success)' in s or str(d) in s))+'\n')
    shutil.rmtree(d/'target')
    print(label,text,flush=True)
    return row,cmds


def batch(stage,names):
    rows,commands = [],{}
    for name,p in names:
        row,cmd = build(name,p)
        rows.append(row)
        if p not in commands:
            commands[p]=cmd
        assert commands[p]==cmd
    bench.run.save(stage+'-build','label source binary text emit llvm mir',rows)
    if stage=='ref':
        info = [output('uname','-srm'),output('lscpu'),output('ldd','--version'),
                output('rustc','-vV',cwd=grid.GRID),output('cargo','-V',cwd=grid.GRID),
                f'pinned CPU {grid.CPU}']
        for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','LD_PRELOAD','GLIBC_TUNABLES',
                  'MALLOC_TRIM_THRESHOLD_','MALLOC_MMAP_THRESHOLD_','CARGO_INCREMENTAL']:
            info.append(f'{k}={os.getenv(k)}')
        (DATA/'environment.txt').write_text('\n'.join(info+[p+'\n'+'\n'.join(c) for p,c in commands.items()])+'\n')


if __name__=='__main__':
    batch('ref',[('base',p) for p in PROFILES])
