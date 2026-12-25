"""Second calibration, using a library fold and externally checked capacity choices."""
import concurrent.futures
import shutil
import time
from tempfile import TemporaryDirectory
from pathlib import Path

from build import compile_one
from common import ROOT, TOOLCHAIN, WORK, baseline, prepare, save
from controls import check
from measure import measure
from workers import identify

SEEDS = [227001 + 827*j for j in range(10)]
ORDER = 220223
CAPACITIES = {
    'empty': '0',
    'small': 'xs.size / 32',
    'half': 'xs.size / 2',
    'full': 'xs.size',
    'estimate': 'xs.size * t.toNat / 4294967296',
    'rounded': 'if t < 0x40000000 then xs.size / 32 else if t ≤ 0x80000000 then xs.size / 2 else xs.size'
}


def family():
    yield 'baseline', baseline('compact')
    for module, fn in [('Reserve', 'gather'), ('Fused', 'fused')]:
        proof = (ROOT/'compact'/(module+'.lean')).read_text()
        for name, expr in CAPACITIES.items():
            src = proof + f'''
def capacity (t : UInt32) (xs : Words) : Nat := {expr}
def target : Kernel := fun t xs => {fn} t xs (capacity t xs)
theorem answer : Goal target := {fn}_ok capacity
'''
            yield f'{fn}-{name}', src


def checked(job):
    name, src = job
    # Clean external replay is separate from the native solution compilation.
    with TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        for f in ('Spec.lean','Spec.olean'):
            shutil.copyfile(WORK/'compact'/f, d/f)
        gate = check(d, src)
        assert gate['ok'], (name,gate)
    build = compile_one(('compact',name,src))
    assert gate['source'] == build['files']['Solution.lean']
    return dict(build, gate=gate)


def sweep():
    start = time.monotonic()
    base = WORK/'compact'
    setup = prepare(base, 'compact')
    shutil.copyfile(ROOT/'compact/Main.lean', base/'Main.lean')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(checked, family()))
    save('library-builds.json', dict(builds=rows, toolchain=TOOLCHAIN, setup=setup,
                                     wall=time.monotonic()-start))
    save('library-workers.json', {'compact/'+b['name']:identify(base/b['name'],b['files']) for b in rows})
    print('Gate and build checks complete', flush=True)
    measure('library-builds.json','library-times.json', ('compact',), SEEDS, ORDER)


if __name__ == '__main__':
    sweep()
