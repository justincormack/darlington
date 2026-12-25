"""Replay reviewed sources in a scratch copy without editing the published results."""
from grade import *
def reproduce(selected):
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        shutil.copy(E.parents[1]/'lean-toolchain',root)
        copy=root/'experiments'/E.name
        shutil.copytree(E,copy,ignore=shutil.ignore_patterns('__pycache__'))
        sp.run([sys.executable,'grade.py',*selected],cwd=copy,check=True)
        for k in selected:
            new=json.loads(gzip.decompress((copy/'data'/'runs'/k/'grades.json.gz').read_bytes()))
            for before,after in zip(grades(k),new,strict=True):
                assert before['ok']==after['ok'],k
                assert before.get('reason')==after.get('reason'),k
                if before['ok']:
                    assert sorted(before['edges'])==sorted(after['edges']),k
                    assert before['axioms']==after['axioms'],k
        print('Matching outcomes and accepted dependencies for',len(selected),'sessions')
if __name__=='__main__':
    reproduce(sys.argv[1:] or sorted(d.name for d in (D/'runs').iterdir()))
