"""Private builds of the resident and recycling services."""
import csv
import io
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tarfile
import tempfile
from statistics import median

HERE = Path(__file__).resolve().parent
GRID = HERE.parent/'06-rust-grid'
sys.path.insert(0,str(GRID))
import bench
from build import CPU, ROOT, output, sha, timed

DATA = bench.run.DATA = HERE/'data'
WORK = ROOT/'.lake/rust09'
WORK.mkdir(parents=True,exist_ok=True)
VARIANTS = ['idiomatic','borrowed']
PROFILES = ['release','1','3','s']
MATRIX = [v+'-'+p for p in PROFILES for v in VARIANTS]
ALL = 'all-release'


def cargo(profile, action='build', stage='a'):
    args = ['cargo',action,'-vv','--release','--locked','--offline','--features','recycle' if stage=='b' else 'selection']
    if profile!='release':
        for flag in ['lto="off"', 'codegen-units=16',
                     'opt-level='+('"s"' if profile=='s' else profile)]:
            args.extend(['--config','profile.release.'+flag])
    return args


def install_receiver(d):
    for f in [GRID/'Cargo.toml', *sorted((GRID/'src').glob('*.rs'))]:
        dest = d/f.relative_to(GRID)
        if not dest.exists() or sha(f)!=sha(dest):
            shutil.copy(f,dest)


def source(d,stage,variant):
    raw = subprocess.check_output(['git','archive','9e1e281:experiments/06-rust-grid',
                                   'Cargo.toml','Cargo.lock','rust-toolchain.toml','src'],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(raw)) as ar:
        ar.extractall(d,filter='data')
    if stage=='b':
        install_receiver(d)
    if variant=='all':
        return
    # Hold the library constant. Instantiate one concrete service in the binary.
    main = d/'src/main.rs'
    txt = main.read_text()
    txt = txt.replace('    matched::{Matched, Native, Seen},\n','')
    if variant=='borrowed':
        txt = txt.replace('    idiomatic::Owned,\n','')
        txt = txt[:txt.index('fn bench<')]+txt[txt.index('fn bench_batch<'):]
    start = txt.index('    match kind.as_str()')
    arm, = [l for l in txt.splitlines() if l.strip().startswith(f'"{variant}" =>')]
    main.write_text(txt[:start]+'    match kind.as_str() {\n'+arm+'\n'+txt[txt.index('        _ => Err("variant"'):])


def edit(d):
    f = d/'src/reduction.rs'
    before = 'words.iter().copied().fold(0, u64::wrapping_add)'
    src = f.read_text()
    assert src.count(before)==1
    f.write_text(src.replace(before,'words.iter().fold(0u64, |a, &x| a.wrapping_add(x))'))


def binary(stage,label):
    return WORK/f'{stage}-{label}'


def objects(lib):
    # Native object payload of the library archive. Cargo does not retain bin objects.
    members = [s for s in output('ar','t',lib).splitlines() if s.endswith('.o')]
    assert members
    return len(members),len(subprocess.check_output(['ar','p',lib,*members]))


def build(stage):
    assert not os.getenv('CARGO_TARGET_DIR')
    rng = random.Random(901)
    rows = []
    info = [f'CPU {CPU}',output('uname','-srm'),output('lscpu'),output('ldd','--version')]
    for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','LD_PRELOAD','GLIBC_TUNABLES',
              'MALLOC_TRIM_THRESHOLD_','MALLOC_MMAP_THRESHOLD_']:
        info.append(f'{k}={os.getenv(k)}')
    for trial in range(5):
        cases = MATRIX+[ALL]
        if trial:
            rng.shuffle(cases)
        for label in cases:
            v,p = label.split('-')
            with tempfile.TemporaryDirectory(dir=WORK) as tmp:
                d = Path(tmp)
                source(d,stage,v)
                if not rows:
                    info += [output('rustc','-vV',cwd=d),output('cargo','-V',cwd=d)]
                for mode in ['clean','cached','edit']:
                    if mode=='edit':
                        edit(d)
                    log = d/(mode+'.log')
                    stats = timed(cargo(p,stage=stage),d,log)
                    text = log.read_text()
                    cmds = [l.strip() for l in text.splitlines() if ' --crate-name activity_grid ' in l]
                    assert len(cmds)==(0 if mode=='cached' else 2),text[-800:]
                    release = d/'target/release'
                    exe = release/'activity-grid'
                    lib = release/'libactivity_grid.rlib'
                    rows.append([trial,label,mode,*stats,len(cmds),*objects(lib),
                                 exe.stat().st_size,sha(lib),sha(exe)])
                    if trial==0 and mode!='cached':
                        name = label+('-edit' if mode=='edit' else '')
                        shutil.copy(exe,binary(stage,name))
                        symbols = [s for s in output('nm','-CS',exe).splitlines()
                                   if 'activity_grid::stream::' in s]
                        assert len(symbols)==2 or v=='all',symbols
                        info += [name,*symbols]
                        if mode=='clean':
                            info += [l[l.index(' --crate-name'):].replace(tmp,'<crate>') for l in cmds]
                            info += [f'{f.name} {sha(f)}' for f in sorted((d/'src').glob('*.rs'))]
        print('build round',trial,flush=True)
    (DATA/f'{stage}-build.txt').write_text('\n'.join(info)+'\n')
    bench.run.save(stage+'-build','trial label mode wall_ns cpu_ns rss_kib rustc_calls objects object_bytes exe_bytes lib_sha exe_sha',rows)
    for label in MATRIX+[ALL]:
        print(label,*[round(median(r[3] for r in rows if r[1:3]==[label,mode])/1e6,1)
                      for mode in ['clean','cached','edit']])


if __name__=='__main__':
    build(sys.argv[1])
