"""Check the Lean modules in private Lake projects without editing prior studies."""
import csv
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE/'data'
WORK = ROOT/'.lake/rust08'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def project(path, target):
    path.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT/'lean-toolchain', path)
    modules = ['Decode']
    shutil.copy(HERE/'Decode.lean', path)
    if target != 'Decode':
        modules += ['Sparse','Grid','Updates']
        sparse = path/'Sparse'
        sparse.mkdir(exist_ok=True)
        for name in ['Core.lean','Proof.lean']:
            shutil.copy(HERE.parent/'02-property-driven-updates/Sparse'/name, sparse)
        shutil.copy(HERE.parent/'03-static-selection/Range.lean', sparse)
        shutil.copy(HERE.parent/'05-activity-grid/Grid.lean', path)
        shutil.copy(HERE/'Updates.lean', path)
    (path/'lakefile.toml').write_text('name = "correspondence"\n' + ''.join(
        f'[[lean_lib]]\nname = "{m}"\n' for m in modules))
    if target == 'oracle':
        shutil.copy(HERE/'Oracle.lean', path)
        with (path/'lakefile.toml').open('a') as f:
            f.write('[[lean_exe]]\nname = "oracle"\nroot = "Oracle"\n')


def timed(cmd, path, **kwargs):
    start = time.perf_counter_ns()
    p = subprocess.run(cmd, cwd=path, text=True, stderr=subprocess.STDOUT,
                       stdout=subprocess.PIPE, **kwargs)
    elapsed = time.perf_counter_ns()-start
    if p.returncode:
        raise RuntimeError(p.stdout[-4000:])
    return elapsed, p.stdout


def measure(target):
    WORK.mkdir(parents=True, exist_ok=True)
    rows = []
    for trial in range(3):
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            path = Path(tmp)
            project(path, target)
            cmd = ['lake','build',target]
            for mode in ['clean','cached']:
                elapsed, log = timed(cmd, path)
                rows.append([trial, mode, elapsed])
                assert 'sorryAx' not in log and 'warning:' not in log, log
                if mode=='clean':
                    evidence = [s.split('.lean:',1)[-1].split("'",1)[-1]
                                for s in log.splitlines() if 'depends on axioms:' in s]
                    assert evidence, log
                    if trial == 0:
                        version = timed(['lean','--version'], path)[1].strip()
                        lines = [version, ' '.join(cmd)]
                        for f in sorted(path.rglob('*.lean')):
                            if '.lake' not in f.relative_to(path).parts:
                                lines.append(f'{sha(f)}  {f.relative_to(path)}')
                        lines.extend("'"+s for s in evidence)
                        (DATA/(target+'.txt')).write_text('\n'.join(lines)+'\n')
    with (DATA/(target+'.csv')).open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['trial','build','wall_ns'])
        w.writerows(rows)
    for mode in ['clean','cached']:
        print(target, mode, median(t for _,m,t in rows if m==mode)/1e6, 'ms')


if __name__=='__main__':
    measure(sys.argv[1])
