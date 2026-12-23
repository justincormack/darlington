"""Perturb linker note size only. Check actual code placement and query work."""
import random
import re
import tempfile
from pathlib import Path
from compile_grid import WORK, bench, binary, cargo, output, sha, source
from emit import build
from study import packets,expected


def rectangles(exe):
    text = output('objdump','-Cd','--no-show-raw-insn',exe)
    fn = text.split('<activity_grid::rectangles>:\n')[1].split('\n\n')[0]
    # Require the same instructions modulo relocated addresses.
    start = int(fn.split(':')[0],16)
    loop = int(next(l for l in fn.splitlines() if 'paddq' in l).split(':')[0],16)
    def norm(line):
        body = line.split(':',1)[1].strip().split('#')[0]
        body = re.sub(r'0x[0-9a-f]+\(%rip\)','off(%rip)',body)
        return re.sub(r'[0-9a-f]+ <','addr <',body)
    return start,loop,[norm(l) for l in fn.splitlines()]


def run():
    v = 'borrowed'
    base = binary('a','borrowed-release')
    _,_,ops = rectangles(base)
    names = [base]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        source(d,'a',v)
        for n in [4,20,36,52]:
            build(d,cargo('release','rustc')+['--bin','activity-grid','--','-C',
                  'link-arg=-Wl,--build-id=0x'+'09'*n])
            exe = binary('a',f'pad{n}')
            exe.write_bytes((d/'target/release/activity-grid').read_bytes())
            exe.chmod(0o755)
            names.append(exe)
    lookup = {}
    for exe in names:
        start,loop,code = rectangles(exe)
        print(exe.name,hex(start),loop%64,code==ops)
        lookup[exe] = [exe.name,sha(exe),start,loop,code==ops]
    rng = random.Random(902)
    rows = []
    for r in range(14):
        for w,s,q,left in [(2305,4,6,0),(4095,1,8,0)]:
            rng.shuffle(names)
            for exe in names:
                bench.RUST = exe
                result = bench.rust(v,'direct','early',w,q,left,packets(w,s,'scan','even'),12)
                assert result[-1]==12*expected(('early',w,s,'scan',q,left,'even')) & bench.verify.MAX
                rows.append([*lookup[exe],w,r,12,*result])
    bench.run.save('placement','exe sha start first_paddq same_ops width round reps '+' '.join(bench.SCOPES)+' digest',rows)


if __name__=='__main__':
    run()
