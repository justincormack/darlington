"""Supplemental within-language reference for the live-carry transfer trial."""
import csv, hashlib, json, os, platform, random, subprocess, sys
from pathlib import Path

evidence=Path('native/origin.json')
if sys.argv[1]=='build':
    sys.path.insert(0,'bench')
    from reserve import Y,runcheck
    from operands import audit, second
    from contextlib import redirect_stdout
    with Path('build/origin.json').open('w') as f, redirect_stdout(f):
        runcheck('origin',[(Y,'Mbase',[Path('pilot/arm.S')],Path('pilot/arm-d.json'))])
    r=json.loads(Path('build/origin.json').read_text())
    for pad,link in zip([0,32],r['links']):
        binary=Path(f'build/origin/Mbase/aarch64/bench{pad}').read_bytes()
        audit(binary)
        link['revised']=second.verify(binary,json.loads(Path('pilot/arm-d.json').read_text()))['paths']
        assert len(link['proof']['paths'])==len(link['revised'])==4
    evidence.write_text(json.dumps(r,indent=2)+'\n')
    sys.exit()

if not __debug__ or platform.machine()!='aarch64': raise RuntimeError('native Arm64 required')
os.sched_setaffinity(0,{6})
links={}
for r in json.loads(Path('native/manifest.json').read_text()):
    if r.get('group')=='early' and r['tag'] in ('Dbase','Abase','ref'):
        links[r['tag'],r['pad']]=r
for pad,r in zip([0,32],json.loads(evidence.read_text())['links']):
    links['Mbase',pad]=dict(r,file=f'build/origin/Mbase/aarch64/bench{pad}')
def execute(r,seed,reps):
    path=Path(r['file'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r['hash']
    return subprocess.check_output(['./ld-linux-aarch64.so.1','--inhibit-cache','--library-path','.',
                                    path,str(seed),str(reps)],text=True,timeout=30).strip()
for r in links.values():
    assert execute(r,360800,0)==r['oracle']
    print(r['file'],r['hash'],r['oracle'],file=sys.stderr)
rng=random.Random(3607)
out=csv.writer(sys.stdout,lineterminator='\n')
out.writerow('seed pad tag hash dense sparse short carry error kernel'.split())
for seed in range(360701,360710):
    for pad in rng.sample([0,32],2):
        for tag in rng.sample(['Mbase','Dbase','Abase','ref'],4):
            r=links[tag,pad]
            vals=dict(line.split() for line in execute(r,seed,190).splitlines())
            out.writerow([seed,pad,tag,r['hash'],*[vals[k] for k in 'dense sparse short carry error kernel'.split()]])
