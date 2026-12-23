"""Generate inspection artefacts and separate counting executables."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from compile_grid import GRID, WORK, VARIANTS, PROFILES, bench, binary, cargo, source, edit, sha


def alter(d,change):
    if change=='edit':
        edit(d)
        return
    if not change:
        return
    f = d/'src/borrowed.rs'
    if change=='iterator':
        before = '.map(|&x| u32::from_le_bytes(x) as usize)'
        after = '.copied().map(u32::from_le_bytes).map(|x| x as usize)'
    else:
        assert change=='collect'
        before = 'Ok(buckets.map(Message::External))'
        after = '''for parts in buckets {
            std::hint::black_box(positions(parts).collect::<Vec<_>>());
        }
        '''+before
    text = f.read_text()
    assert text.count(before)==1
    f.write_text(text.replace(before,after))


def build(d,cmd,**opts):
    start = time.perf_counter_ns()
    p = subprocess.run(cmd,cwd=d,capture_output=True,text=True,**opts)
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:])
    return time.perf_counter_ns()-start


def probe(d,cmd):
    f = d/'src/main.rs'
    before = '    if count == "test" {'
    assert f.read_text().count(before)==1
    text = f.read_text().replace(before,'    if count == "probe" {return probe::<G>(c,wire);}\n'+before)
    f.write_text(text+(GRID/'counters.rs').read_text())
    build(d,cmd)
    return d/'target/release/activity-grid'


def inspect_build(stage,label):
    v,p,*change = label.split('-')
    cmd = cargo(p,stage=stage)
    out = WORK/(stage+'-ir')/label
    out.mkdir(parents=True,exist_ok=True)
    exe = binary(stage,label)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        source(d,stage,v)
        alter(d,change[0] if change else '')
        build(d,cmd)
        release = d/'target/release'
        app = release/'activity-grid'
        if change and change[0] in ['iterator','collect']:
            shutil.copy(app,exe)
        assert sha(app)==sha(exe),label
        ns = build(d,cmd,env={**os.environ,'RUSTFLAGS':'--emit=llvm-ir,mir'})
        ir_sha = sha(app)
        for ext in ['ll','mir']:
            files = sorted((release/'deps').glob('*.'+ext))
            assert files
            (out/('grid.'+ext)).write_bytes(b'\n'.join(f.read_bytes() for f in files))
        counter = probe(d,cmd)
        shutil.copy(counter,out/'probe')
        return [label,sha(exe),ir_sha,sha(counter),ns]


def generate(stage):
    from study import labels
    names = labels('code') if stage=='a' else labels('b')
    rows = []
    for label in names:
        rows.append(inspect_build(stage,label))
        print(label,rows[-1][1]==rows[-1][2],flush=True)
    bench.run.save(stage+'-emit','label timed_sha emit_sha probe_sha emit_ns',rows)


if __name__=='__main__':
    generate(sys.argv[1])
