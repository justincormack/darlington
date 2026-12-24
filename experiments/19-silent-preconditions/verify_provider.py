"""Exercise the optional request path independently of the maintainers."""
from common import *
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    shutil.copyfile(M/'request.py',d/'request.py')
    for key,name in [('proof','Model.lean'),('summary','summary.md')]:
        p=sp.Popen(['python3','request.py',key],stdout=sp.PIPE,cwd=d)
        assert not (d/name).exists()
        for _ in range(100):
            if (d/('.ask-'+name)).exists():break
            time.sleep(.04)
        else:raise RuntimeError(name)
        shutil.copyfile(M/name,d/name)
        out,_=p.communicate(timeout=6)
        assert p.returncode==0 and out==(M/name).read_bytes()+b'\n'
        print(name,'requested and received')
