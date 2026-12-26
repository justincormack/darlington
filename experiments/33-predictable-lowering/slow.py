"""Diagnostic only. Uses long_guard.py and the original caller, never rescores."""
from build import *
sys.path.insert(0,str(ROOT/'native'))
import run as native
os.sched_setaffinity(0,{7})
old=cli.read(ROOT/'native/primary/raw.json.gz')
tests=old['tasks']['B']['tests']
assert all(hashfile(ROOT/'native'/k)==old['sources'][k] for k in ['native.c','probe.S'])
keys=['BHbaseRust','BHbaseM3','BHbaseM0']
by={(r['key'],r['pad']):r for r in cli.records(D/'long-guard.csv')}
for k in keys[1:]:
    for pad in ['0','32']:
        r=by[k,pad]
        assert r['sha']==tests[k][pad]['sha256'] and r['status']=='0'
        tests[k][pad]=dict(sha256=r['sha'],status=0)
dest=ROOT/'diagnostic'
dest.mkdir(exist_ok=True)
blocks=[]
for seed in native.SEEDS:
    for p in random.Random(seed).sample([0,32],2):
        paths={k:BUILD/k/f'{p}.so' for k in keys}
        assert all(hashfile(f)==tests[k][str(p)]['sha256'] for k,f in paths.items())
        blocks.append(native.measure('B',paths,seed,p,15))
        print(seed,p,blocks[-1]['seconds'],flush=True)
data=dict(caller=hashfile(native.EXE),seeds=native.SEEDS,manifest=[v for v in old['manifest'] if v['key'] in keys],
          tasks={'B':dict(ref=keys[0],tests={k:tests[k] for k in keys},timing=blocks)})
cli.write(dest/'raw.json.gz',data)
native.summarize(cli.read(dest/'raw.json.gz'),dest)
