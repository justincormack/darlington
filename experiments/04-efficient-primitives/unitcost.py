"""Compile each exported definition with just its local dependencies."""
from measure import HERE, P, BIN, LEAN, timed, save, re
from random import Random


def units():
    src = (HERE/'Ops.lean').read_text().split('@[extern')[0]
    blocks = re.split(r'(?=^@\[export|^structure)',src,flags=re.M)
    base = blocks.pop(0)
    wide = next(b for b in blocks if b.startswith('structure'))
    blocks.remove(wide)
    defs = {b.split()[1][:-1]: b for b in blocks}
    uses = {'rot_const':'rot_fix','rot_const_lib':'rot_lib','clz_fix':'pop_fix'}
    for fn,b in defs.items():
        yield fn,base+(wide if fn.startswith('wide') else defs.get(uses.get(fn),''))+b


if __name__=='__main__':
    rows = []
    rng = Random(97)
    jobs = list(units())
    for r in range(3):
        rng.shuffle(jobs)
        for fn,src in jobs:
            (P/'UnitTest.lean').write_text(src)
            for step,cmd in [('emit',[LEAN,'-c','UnitTest.c','UnitTest.lean']),
                             ('O3',[BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c','UnitTest.c'])]:
                rows.append([r,fn,step,*timed(cmd,P,P/'build.log')])
    save('unit-cost','round fn step wall_ns cpu_ns rss_kib',rows)
