"""Generate two alternative Arm steps in each of the frozen A/D callers."""
import sys
sys.path.insert(0, 'bench')
from reserve import Y, variants, runcheck
from operands import audit, second
from trial import Path, sha, json

def extra():
    for tag, srcs, mp in variants(Y):
        if tag in ('Aactive','Afinal','Dactive','Dfinal'):
            step, cuts = (('workers/A/base/step.rs','repair/A-arm-1.json') if tag[0]=='A'
                          else ('native/quad.S','native/quad.json'))
            yield Y, tag+'Alt', [Path(step),*srcs[1:]], Path(cuts)

if __name__=='__main__':
    root=Path('build/supplement')
    with (root.parent/'supplement.jsonl').open('w') as f:
        from contextlib import redirect_stdout
        with redirect_stdout(f):
            runcheck('supplement',extra())
    for rec in map(json.loads,(root.parent/'supplement.jsonl').read_text().splitlines()):
        for pad,l in zip((0,32),rec['links']):
            exe=root/rec['tag']/Y/f'bench{pad}'
            blob=exe.read_bytes()
            assert sha(exe)==l['hash']
            audit(blob)
            cfg=json.loads(Path(l['proof']['map']).read_text())
            proof=second.verify(blob,cfg)
            assert proof['bytes']==l['proof']['leaf']
            l['revised']=proof['paths']
        print(json.dumps(rec),flush=True)
