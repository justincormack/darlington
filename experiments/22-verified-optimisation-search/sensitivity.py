"""Check the library result under class rotation and four worker addresses."""
import json
import os
import random
import re
import shutil
from common import DATA, WORK, digest, run, save
from measure import CPU, sibling
from oracle import expected

NAMES = ('baseline', 'gather-full', 'gather-half', 'fused-full')
PADS = (0,16,32,48)
SEEDS = [228800 + 391*i for i in range(11)]


def build(row, pad):
    name = row['name']
    d = WORK/'sensitivity'/name/str(pad)
    d.mkdir(parents=True, exist_ok=True)
    base = WORK/'compact'/name
    for f in ['Spec.c','Solution.c','Main.lean','Spec.olean','Solution.olean']:
        if f in row['files']:
            assert digest((base/f).read_bytes()) == row['files'][f]
        shutil.copyfile(base/f, d/f)
    # Rotate classes. Keep outputs labelled by the original class.
    harness = (d/'Main.lean').read_text().replace('for k in [:if small then 2 else 10] do',
        'for j in [:10] do\n    let k := (j + seed)%10')
    (d/'Main.lean').write_text(harness)
    (d/'pad.c').write_text(f'__asm__(".text\\n.balign 16\\n.global layout_pad\\nlayout_pad:\\n.fill {pad},1,0x90");\n')
    run(d, ['lean','-j2','-c','Main.c','Main.lean'])
    run(d, ['leanc','-O3','Spec.c','pad.c','-Wl,-u,layout_pad','Solution.c','Main.c','-o','bench'])
    nm = run(d,['nm','-S','bench'])[0].stdout
    loops = [l.split() for l in nm.splitlines() if 'foldlMUnsafe_fold' in l and re.search(r'spec__\d+$',l)]
    addr, size, _, sym = max(loops, key=lambda x:int(x[1],16))
    return dict(address=int(addr,16), size=int(size,16), loop=sym,
                files={f:digest((d/f).read_bytes()) for f in ('Main.lean','Solution.c','bench')})


if __name__ == '__main__':
    builds = json.loads((DATA/'library-builds.json').read_text())['builds']
    meta = {}
    for result in builds:
        name = result['name']
        if name not in NAMES:
            continue
        items = [build(result,p) for p in PADS]
        assert len({x['address']%64 for x in items})==4
        assert len({x['size'] for x in items})==1
        meta[name] = items
    os.sched_setaffinity(0,{CPU})
    rng = random.Random(2211)
    rows = []
    for j,seed in enumerate(SEEDS):
        sums = expected('compact', seed)
        pairs = [(k,p) for p in PADS for k in NAMES[1:]]
        for name,pad in rng.sample(pairs,len(pairs)):
            ts = {}
            order = rng.sample(['baseline',name],2)
            before = sibling()
            for k in order:
                d = WORK/'sensitivity'/k/str(pad)
                p = run(d,['./bench',str(seed)])[0]
                assert not p.stderr
                numbers = [list(map(int,l.split())) for l in p.stdout.splitlines()]
                assert [r[0] for r in numbers] == [(i+seed)%10 for i in range(10)]
                assert [r[1] for r in sorted(numbers)] == sums
                ts[k] = [r[2] for r in sorted(numbers)]
            rows.append(dict(name=name,pad=pad,seed=seed,rep=j,ns=ts,order=order,
                             sibling=[b-a for a,b in zip(before,sibling())]))
    save('sensitivity.json',dict(meta=meta,rounds=rows,seeds=SEEDS))
