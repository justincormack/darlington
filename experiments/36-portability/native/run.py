"""Native Arm only. Workload generation and timing are inside each frozen ELF."""
from pathlib import Path
import csv, hashlib, json, os, platform, random, subprocess, sys

CPU=6
if not __debug__ or platform.machine()!='aarch64':
    raise RuntimeError('requires native Arm64 with assertions')
os.sched_setaffinity(0,{CPU})
assert os.sched_getaffinity(0)=={CPU}
assert Path(f'/sys/devices/system/cpu/cpu{CPU}/topology/thread_siblings_list').read_text().strip()==str(CPU)
manifest=json.loads(Path('native/manifest.json').read_text())
for rec in manifest:
    assert hashlib.sha256(Path(rec['file']).read_bytes()).hexdigest()==rec['hash']
links={(r['group'],r['tag'],r['pad']):r for r in manifest if 'tag' in r}

def run(r,*args):
    prefix=[] if r['group']=='ir' else ['./ld-linux-aarch64.so.1','--inhibit-cache','--library-path','.']
    payload=Path('build/fixed.bin').read_bytes() if r['group']=='fixed' else None
    return subprocess.check_output(prefix+[r['file'],*map(str,args)],input=payload,timeout=30)

def check():
    for r in manifest:
        if 'oracle' not in r: continue
        b=run(r,360800,0) if 'tag' in r else run(r)
        result=hashlib.sha256(b).hexdigest() if r['group']=='fixed' else b.decode().strip()
        # The silent demo signals success via exit code, like diagnostic/run.sh.
        if r["file"].endswith("-demo"):
            assert not b
            result="direct call ok"
        assert result==r['oracle'],(r['file'],result,r['oracle'])
        print(r['file'],r['hash'],result,flush=True)

def steal():
    row=next(l for l in Path('/proc/stat').read_text().splitlines() if l.startswith(f'cpu{CPU} '))
    return int(row.split()[8])

def measure(mode):
    keys='dense sparse short carry error kernel'.split()
    rows=csv.writer(sys.stdout,lineterminator='\n')
    rows.writerow(['group','block','seed','pad','tag','hash','steal_ticks',*keys])
    if mode=='calibrate':
        jobs=[('early',['ref','dup'],[3623]*9)]
    elif mode=='train':
        jobs=[('late',['Aactive','AactiveAlt','Dactive','DactiveAlt'],[36180]*3)]
    else:
        jobs=[]
        for g in ('early','late'):
            tags=[t for group,t,p in links if p==0 and group==g]
            if g=='late':
                tags.extend(t for group,t,p in links if p==0 and group=='supplement')
                tags.extend(['Adual','Ddual'])
            jobs.append((g,tags+['dup'],range(360701,360710)))
    for g,tags,seeds in jobs:
        rng=random.Random(dict(calibrate=3623,train=36180,reserve=3607,repeat=3608)[mode])
        for block,seed in enumerate(seeds,1):
            for pad in rng.sample([0,32],2):
                for t in rng.sample(tags,len(tags)):
                    label='ref' if t=='dup' else t
                    group='supplement' if t.endswith('Alt') else 'early' if t.endswith('dual') else g
                    r=links[group,label,pad]
                    tick=steal()
                    values=dict(line.split() for line in run(r,seed,190).decode().splitlines())
                    rows.writerow([g,block,seed,pad,t,r['hash'],steal()-tick,*[values[k] for k in keys]])
                    sys.stdout.flush()

if sys.argv[1]=='check': check()
else: measure(sys.argv[1])
