"""Inspect retained array capacity in separate, untimed harnesses."""
import json
import re
import tempfile
from pathlib import Path

from common import DATA, WORK, digest, run, save
from oracle import expected

SEED = 227001


def probe(build, sums):
    d = WORK/'compact'/build['name']
    for f in ['Spec.c','Solution.c','Main.c']:
        assert digest((d/f).read_bytes()) == build['files'][f]
    src = (d/'Main.c').read_text()
    src = 'extern int dprintf(int, const char *, ...);\n' + src

    def inserted(m):
        a = 'lean_ctor_get(' + m[1] + ',0)'
        return m[0]+f'\ndprintf(2, "%zu %zu\\n", lean_array_size({a}), lean_array_capacity({a}));'

    src,n = re.subn(r'(\w+) = l_target\([^;]+;', inserted, src)
    assert n == 1
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        folder = Path(tmp)
        (folder/'Probe.c').write_text(src)
        run(folder,['leanc','-O3',str(d/'Spec.c'),str(d/'Solution.c'),'Probe.c','-o','probe'])
        p = run(folder,['./probe',str(SEED)])[0]
    assert [int(l.split()[1]) for l in p.stdout.splitlines()] == sums
    pairs = [tuple(map(int,l.split())) for l in p.stderr.splitlines()]
    assert len(pairs) == 800 and all(a<=b for a,b in pairs)
    out = []
    start = 0
    for length in [4]*8 + [384,384]:
        block = pairs[start:start+length]
        out.append(dict(traces=length,live=sum(r[0] for r in block),slots=sum(r[1] for r in block)))
        start += length
    return out


if __name__ == '__main__':
    builds = json.loads((DATA/'library-builds.json').read_bytes())['builds']
    sums = expected('compact',SEED)
    save('capacity.json',{b['name']:probe(b,sums) for b in builds})
