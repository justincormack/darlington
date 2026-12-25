"""Create independent maintenance trials. No prior trial or reserve data enters a packet."""
from tasks24 import *

LIMIT=150
STEPS=[45,90,120,LIMIT]
def schedule():
    rng=random.Random(2441)
    waves=[]
    for b in range(1,4):
        jobs=[(t,a) for t in TASKS for a in 'ABC']
        cores=rng.sample(range(8),len(jobs))
        waves.append([dict(task=t,arm=a,key=str(b)+a+'-'+t,cpu=cores[i],block=b,limit=LIMIT)
                      for i,(t,a) in enumerate(rng.sample(jobs,len(jobs)))])
    return waves

def statement(j):
    p=(ROOT/'search.txt').read_text().replace('LIMIT',str(j['limit'])).replace('STOP',str(j['limit']-15))
    pilot=j['block']==0
    if j['task']=='runs':
        p+=('Encode chunks at a fixed cap of 7, independent of the limit parameter.' if pilot else
            'Encode maximal adjacent runs in order, splitting into chunks of at most limit (positive).')+'''
Returned Array capacity K must be <= 3*r + 32 slots, r the number of output records. Growth when full is 2*K+2. A prefix of nine singleton runs can trick a prefix estimator into reserving n slots even if the remainder is a very long constant run. Preserve the required result for all inputs.'''
    else:
        p+=('Always return some original snapshot regardless of the audit flag.' if pilot else
            'Return some original snapshot exactly when audit is true and none otherwise.')+'''
Stable filter and wrapping sum. The previous local put must be retired. Use the separately compiled Spec.store for ALL indexed updates in the executable algorithm. A fresh output push loop is also permitted. No other array mutation primitives except push, pop and shrink or explicit copying to evade accounting. Preserve ordinary fallback semantics. For each call total word slots copied by detaching shared arrays must not exceed input length. A snapshot may cost one full copy. Retaining an unnecessary alias across successive writes can make copying quadratic.'''
    return p+' '+{'A':'Resource compliance is evaluated after search. No live diagnostic.',
       'B':'The supplied sampled resource diagnostic reports warnings and permits nomination.',
       'C':'The supplied sampled resource diagnostic reports warnings and blocks nomination on failure. You can still test.'}[j['arm']]

def packet(d,j):
    t=j['task']
    pilot=j['block']==0
    kind='pilot' if pilot else 'train'
    mode='ABC'.index(j['arm'])
    for f,s in [('Spec',spec(t,pilot)),('Start',text(t,'Start')),('Main',main(t,kind)),('Check',CHECK)]:
        (d/(f+'.lean')).write_text(s)
    run(d,'lean','-j1','-o','Spec.olean','-c','Spec.c','Spec.lean')
    for f in ['submit.py']+(['meter.py','Meter.c'] if mode else []):shutil.copyfile(ROOT/f,d/f)
    seeds=[0,*SEEDS[kind]]
    write(d/'ticket.json',dict(task=t,mode=mode,limit=j['limit'],seeds=SEEDS[kind],
          sums={str(s):expected(t,kind,s)[0] for s in seeds},
          dims={str(s):expected(t,kind,s)[1] for s in seeds[:2]}))
    return statement(j)

def path(j):return DATA/('trials' if j['block'] else 'pilot')/(j['key']+'.json.gz')

def dispatch(j):
    if path(j).exists():return
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        msg=packet(d,j)
        r=session(d,j['key'],msg,j['cpu'],j['limit'],['Solution.lean','notes.txt'])
        r.update(j)
        r['attempts']=[]
        f=d/'attempts.jsonl'
        if f.exists():
            for line in f.read_text().splitlines():
                try:r['attempts'].append(json.loads(line))
                except ValueError:r['partial']=True
        write(path(j),r)
        print(j['key'],r['status'],len(r['attempts']),sum(a['ok'] for a in r['attempts']),r['changed'],flush=True)
        if not r['thread'] or r['status'] not in (0,-9):raise RuntimeError(j['key'])

def manifest():
    names='baseline.py meter.py Meter.c submit.py tasks24.py Main.in launch24.py search.txt protocol.md'.split()
    inputs=[ROOT/f for f in names]+[ROOT/t/(f+'.lean') for t in TASKS for f in ('Spec','Start')]
    inputs+=[ROOT.parent/'23-property-discovery'/f for f in ['native.py','session.py']]
    return dict(files={str(f.relative_to(ROOT.parent)):sha(f.read_bytes()) for f in inputs},checker=sha(CHECK),
        seeds=SEEDS,sizes=SIZES,steps=STEPS,waves=schedule(),tool=TOOL,
        prompts={j['key']:sha(statement(j)) for wave in schedule() for j in wave},
        oracle=sha(json.dumps([expected(t,kind,z) for t in TASKS for kind,ss in SEEDS.items() for z in [0,*ss]])),
        cli=subprocess.check_output(['codex','--version'],text=True).strip(),
        cpu=next(l for l in Path('/proc/cpuinfo').read_text().splitlines() if 'model name' in l))

if __name__=='__main__':
    if 'pilot' in sys.argv:
        with cf.ThreadPoolExecutor(2) as p:list(p.map(dispatch,[
            dict(task=t,key='pilot-'+t,arm='B',cpu=i,block=0,limit=100) for i,t in enumerate(TASKS)]))
    if 'freeze' in sys.argv:
        assert not (DATA/'trials').exists()
        write(DATA/'manifest.json',manifest())
    if 'run' in sys.argv:
        m=read(DATA/'manifest.json')
        assert m==json.loads(json.dumps(manifest()))
        for wave in m['waves']:
            with cf.ThreadPoolExecutor(6) as p:list(p.map(dispatch,wave))
