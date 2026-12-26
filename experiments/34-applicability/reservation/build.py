"""Generate both solutions using just the pure runs() source generator from E24."""
from pathlib import Path
import subprocess, sys, tempfile, os, hashlib, json, shutil
here = Path(__file__).resolve().parent
old = here.parents[1]/'24-typed-low-level'
sys.path.insert(0, str(old))
sys.dont_write_bytecode=True
import meter

def text(task, name):
    return (old/task/(name+'.lean')).read_text()

def run(*args):
    subprocess.run(args,check=True)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build():
    code=(old/'examples.py').read_text()
    scope={'text':text}
    exec(code[code.index('def runs('):code.index('def build(')],scope)
    os.environ['LEAN_PATH']='.'
    Path('Spec.lean').write_text(text('runs','Spec'))
    shutil.copy(old/'Bounds.lean','.')
    shutil.copy(old/'Reservation.lean','.')
    shutil.copy(here/'Threshold.lean','.')
    shutil.copy(here/'Main.lean','.')
    run('lean','-o','Spec.olean','-c','Spec.c','Spec.lean')
    for f in ('Bounds','Reservation','Threshold'):
        run('lean','-o',f+'.olean',f+'.lean')
    hashes={}
    for k in [32,64]:
        Path('Solution.lean').write_text(scope['runs'](0 if k==32 else 2)+'\n#print axioms answer\n')
        run('lean','-o','Solution.olean','-c','Solution.c','Solution.lean')
        run('lean','-c','Main.c','Main.lean')
        Path('Audit.c').write_text(meter.driver(Path('Main.c').read_text(),'runs'))
        run('leanc','-O3','-c','Solution.c','-o','Solution.o')
        run('leanc','-O3','Spec.c','Solution.o','Main.c','-o','bench'+str(k))
        run('leanc','-O3','Spec.c','Solution.o','Audit.c',old/'Meter.c',*meter.WRAP,'-o','audit'+str(k))
        hashes[k]={str(p):sha(p) for p in sorted(Path('.').glob('*')) if p.suffix in ('.lean','.c','.o') or p.name.endswith(str(k))}
    return hashes

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        print(build())
