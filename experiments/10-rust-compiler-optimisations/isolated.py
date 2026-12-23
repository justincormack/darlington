from matrix import WORK, HERE, args, source, bench, sha, output, re
from statistics import median
import random
import shutil
import subprocess

names=['base','scalar','lanes','pairs']
rows=[]
for v in names:
    d=WORK/('isolated-'+v)
    d.mkdir(exist_ok=True)
    source(d,v)
    (d/'src/bin').mkdir(exist_ok=True)
    shutil.copy(HERE/'isolated.rs',d/'src/bin/isolated.rs')
    subprocess.run(args('3')+['--bin','isolated'],cwd=d,check=True,capture_output=True)
    exe=d/'target/release/isolated'
    body=output('objdump','-Cd','--no-show-raw-insn',exe).split('<isolated::kernel>:\n')[1].split('\n\n')[0]
    (d/'kernel.asm').write_text(body)
    rows.append([v,sha(exe),body.count('paddq')])
bench.run.save('isolated-code','variant binary paddq',rows)
rng=random.Random(102)
rows=[]
for r in range(14):
    for n in [768,2304,4094]:
        rng.shuffle(names)
        for v in names:
            exe=WORK/('isolated-'+v)/'target/release/isolated'
            rows.append([v,n,r,*map(int,output(exe,str(n)).split())])
bench.run.save('isolated','variant n round reps ns digest',rows)
for v in names:
    print(v,[round(median(t/k for x,w,r,k,t,_ in rows if r>=5 and v==x and w==n),1)
             for n in [768,2304,4094]])
