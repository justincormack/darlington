"""Negative controls on a disposable prepared client."""
from pathlib import Path
import subprocess as sp
import tempfile,sys
root=Path(sys.argv[1]).resolve()
file=root/'src/main.rs'
src=file.read_text()
bin=root/'target/release/client37'
for label,mode,a,b in [
    ('range-end','range','t.range(k..end)','t.range(k..end - 1)'),
    ('missed-update','churn','t.insert(k, v.as_slice())','t.insert(k, &[1u8; 64][..])'),
    ('wrong-delete','churn','t.remove(k).unwrap()', 't.remove(k+1).unwrap()'),
    ('uncommitted','crash','w.commit().unwrap();\n        let w = db.begin_write()', 'w.abort().unwrap();\n        let w = db.begin_write()')]:
    assert src.count(a)==1, a
    try:
        file.write_text(src.replace(a,b))
        sp.run(['cargo','build','--release','--locked'],check=True,cwd=root)
        with tempfile.TemporaryDirectory() as d:
            db=d+'/data'
            sp.run([bin,'init',db,'41','51'],check=True)
            if mode=='crash':
                assert sp.run([bin,'crash',db,'41']).returncode==73
            result=sp.run([bin,'recover' if mode=='crash' else 'check',db,'41',mode],capture_output=True)
            assert result.returncode==101 and b'assertion' in result.stderr, result.stderr[:200]
            print(label,result.stderr.decode().splitlines()[1])
    finally:
        file.write_text(src)
