"""Repeat the five rejected pilot builds after allowing reduced-arity entry points."""
from launch24 import *

def retry(f):
    r=read(f)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        packet(d,r)
        (d/'origin').write_text(str(time.monotonic()))
        for a in r['attempts']:
            if not a.get('error','').startswith('expected one non-inline'):continue
            (d/'Solution.lean').write_text(a['src'])
            run(d,'python3','submit.py',a['name'])
        return [json.loads(l) for l in (d/'attempts.jsonl').read_text().splitlines()]

if __name__=='__main__':
    path=DATA/'retry.json.gz'
    if '--check' not in sys.argv:
        with cf.ThreadPoolExecutor(2) as p:
            write(path,list(p.map(retry,sorted((DATA/'pilot').iterdir()))))
    for attempts in read(path):
        for a in attempts:
            print(a['name'],a['ok'],len(a['flags']))
            assert a['ok'] and 'proof' in a
