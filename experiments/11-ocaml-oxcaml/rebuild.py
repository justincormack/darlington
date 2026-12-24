"""Test the edited signature, then time a body-only logging change and relink."""
from tools11 import WORK,DATA,run,compiler,save,sha
import shutil
import time


def rebuild():
    samples,tests,logs=[],[],[]
    for arm in ['A','B3','C3']:
        orig=WORK/(arm+'-edit-normal')
        d=WORK/('rebuild-'+arm)
        if d.exists():
            shutil.rmtree(d)
        d.mkdir()
        for p in orig.iterdir():
            if p.suffix in ('.o','.cmi','.cmx'):
                shutil.copy(p,d/p.name)
        shutil.copy(orig/"window.mli",d/"window.mli")
        cmd=compiler('A' if arm=='A' else 'B')+([] if arm=='A' else ['-O3'])
        module='raw' if arm=='C3' else 'reductions'
        link=['-I','+unix','unix.cmxa','cells.cmx','observer.cmx','window.cmx',
              module+'.cmx','grid.cmx','driver.cmx','-o','app']
        for test,body in [('scalar','let x = v.length in saved := (fun () -> x)'),
                          ('cache','saved := (fun () -> v.length)'),
                          ('extract','let b = v.buf in saved := (fun () -> Bytes.length b)')]:
            src='''let saved = ref (fun () -> 0)
let log (v : Window.tMODE) = BODY
let submit cells marks v = Window.update cells marks log v
'''
            src=src.replace('MODE',' @ local' if arm=='C3' else '').replace('BODY',body)
            (d/'test.ml').write_text(src)
            p=run(cmd+['-c','test.ml'],d,check=False)
            assert bool(p.returncode)==(arm=='C3' and test!='scalar'),p.stderr
            tests.append([arm,test,p.returncode,sha(d/'test.ml')])
            if p.returncode:
                assert 'local' in p.stderr
                logs.extend([test,p.stderr.rstrip()])
        source=(orig/'window.ml').read_text()
        # Equivalent body edit in the hidden consumer, public .cmi unchanged.
        edited=source.replace('  log v;','  let record = log in record v;')
        assert source!=edited
        for r in range(6):
            (d/'window.ml').write_text(edited if r%2==0 else source)
            t=time.monotonic_ns()
            run(cmd+['-opaque','-c','window.ml'],d)
            mid=time.monotonic_ns()
            run(cmd+link,d)
            end=time.monotonic_ns()
            assert sha(d/'window.cmi')==sha(orig/'window.cmi')
            samples.append([arm,r,mid-t,end-mid,sha(d/'window.ml'),sha(d/'app')])
    save('rebuild','arm round compile_ns link_ns source binary',samples)
    save('callbacks','arm edit exit source',tests)
    (DATA/'callbacks.txt').write_text('\n'.join(logs)+'\n')


if __name__=='__main__':
    rebuild()
