"""Generate evidence packets, freeze the session schedule and archive independent trials."""
from tasks import *
from discover import corpus
import shutil, sys

ARMS=['A','B','C','D','E','F1','F2']
LIMIT=135
STEPS=[30,60,90,135]
RULES="""During one call, limit the sum of array lengths at nonexclusive indexed updates to the input length. Allow at most eight direct constructor allocations beyond one per output element whose type is a pair. These sampled properties concern direct lean_array_uset and lean_alloc_ctor operations in generated Solution C. They describe an old word-filtering study and may not suit this task. The first training seed is used for diagnostic checks when available."""
NOTES={
'D':"""Two mechanisms from a word filtering study. Keeping an old array alive across a tentative indexed write can force a whole-buffer copy on every iteration. A caller's retained snapshot may instead incur only one useful copy. Temporary tuples carrying loop state may allocate on every iteration even when no value is emitted. Required result pairs still need storage. Generated C can show helpers that never execute, and both mechanisms were absent from many slow implementations.""",
'E':RULES,'F1':RULES,'F2':RULES,
'N':"""From a word filtering study, avoid retaining an alias across a write if it could copy the buffer at every step. Avoid building and immediately unpacking loop-state tuples. A single initial copy for a retained input and pairs required in the result are legitimate. Check that mistakes do not recur on rejection paths.""",
'Y':"""From a word filtering study, pass a single owner of the current destination to each write so the buffer can be reused. Carry loop state in separate scalar and array parameters. A single initial copy for a retained input and pairs required in the result are legitimate. Preserve this design across rejection paths."""}

def evidence():
    rows=[]
    for r,o,a in corpus():
        if r['group']!='discovery' or not r['worker']:continue
        src=a['src']
        rows.append(dict(index='machine' if 'USize' in src else 'other',
                         writes=int('.uset ' in src),push=int('.push ' in src),
                         reserve=int('emptyWithCapacity' in src),fold=int('foldl' in src),
                         **{f:v for f,v in o.items() if f!='id'}))
    random.Random(235).shuffle(rows)
    table(DATA/'history.csv',rows)
    eligible=[r for r in records(PREV/'data/candidates.csv') if r['candidate'] in
              {x['id'] for x in records(DATA/'split.csv') if x['group']=='discovery'}
              and r['verified']=='1' and r['complete']=='1']
    win=min(eligible,key=lambda x:float(x['median']))
    source=read(PREV/('data/trials/'+win['id']+'.json.gz'))['attempts'][int(win['i'])-1]['src']
    assert sha(source)==win['source']
    (DATA/'winner.txt').write_text((PREV/'compact/Spec.lean').read_text()+'\n'+source)

def schedule():
    rng=random.Random(236)
    jobs=[]
    for b in [1,2,3]:
        extras=iter(rng.sample(['N','Y'],2))
        for t in rng.sample(TASKS,3):
            pairs=[(t,a) for a in ARMS]
            if t!='runs':pairs.append(('partition',next(extras)))
            rng.shuffle(pairs)
            jobs.append([dict(key=f'{b}{a}-{task}',task=task,arm=a,cpu=i,block=b,limit=LIMIT)
                         for i,(task,a) in enumerate(pairs)])
    return jobs

def packet(d,job):
    t,a=job['task'],job['arm']
    limit=job['limit']
    cfg=dict(task=t,mode={'F1':1,'F2':2}.get(a,0),limit=limit,seeds=SEEDS['training'],sums=sums(t,'training'),
             lengths=[n for c,s,n in lengths('training',SEEDS['training'][0])],multiplier=2 if t=='partition' else 3)
    for name,txt in [('Spec',source(t,'Spec')),('Start',source(t)),('Main',harness(t,'training')),('Check',CHECK)]:
        (d/(name+'.lean')).write_text(txt)
    run(d,'lean','-j1','-o','Spec.olean','-c','Spec.c','Spec.lean')
    shutil.copyfile(ROOT/'submit.py',d/'submit.py')
    write(d/'ticket.json',cfg)
    msg=(ROOT/'search.txt').read_text().replace('LIMIT',str(limit))
    msg+=dict(compact='Stable filter below runtime threshold and wrapping sum.',partition='Stable partition below threshold and remaining elements.',runs='Maximal run-length encoding as (value, positive Nat length).')[t]
    msg+=' Class pairs unique then retained input. '+('Long constant runs, variable runs, mostly singletons and short inputs.' if t=='runs' else 'Sparse, random half, clustered dense and short half.')
    msg+=f" For the first pair of classes combined on the first training seed, total output array slots must be at most {cfg['multiplier']} times total live elements plus 160. Count both arrays for partition. Same limit on reserve."
    if a=='B':
        shutil.copyfile(DATA/'winner.txt',d/'winner.txt')
        msg+=' See winner.txt for a previous verified optimisation of a related compaction task. Its old storage objective differed.'
    if a=='C':
        shutil.copyfile(DATA/'history.csv',d/'history.csv')
        msg+=' See history.csv for old compaction results. Source indicators describe whole files. Ratios relative to filter then fold, c0-c9 unique/retained pairs sparse, random half, clustered half, dense, short half. Training is absolute ns. Empty cells missing. Code bytes and sparse slots if available.'
    if a in NOTES:msg+=' '+NOTES[a]
    if cfg['mode']:
        for f in ('probe.py','rules.py'):shutil.copyfile(ROOT/f,d/f)
        msg+=' Checker violations '+('are advisory.' if a=='F1' else 'block delivery. You may still measure them.')
    return msg

def trial(job):
    key=job['key']
    path=DATA/('calibration' if job['block']==0 else 'trials')/(key+'.json.gz')
    if path.exists():return
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        msg=packet(d,job)
        rec=session(d,key,msg,job['cpu'],job['limit'],['Solution.lean','notes.txt'])
        rec.update(job)
        tries=d/'attempts.jsonl'
        rec['attempts']=[]
        if tries.exists():
            for l in tries.read_text().splitlines():
                try:rec['attempts'].append(json.loads(l))
                except ValueError:rec['partial']=True
        write(path,rec)
        print(time.strftime('%T'),key,rec['status'],len(rec['attempts']),sum(x['ok'] for x in rec['attempts']),rec['changed'],flush=True)
        if not rec['thread'] or (rec['status'] not in [0,-9] and not rec['attempts']):raise RuntimeError(key)

def manifest():
    files=list(ROOT.glob('*.py'))+[ROOT/'Main.in',ROOT/'search.txt',ROOT/'protocol.md',DATA/'winner.txt',DATA/'history.csv']
    files+=[f for t in TASKS for f in (ROOT/t).glob('*.lean')]
    return dict(files={str(f.relative_to(ROOT)):sha(f.read_bytes()) for f in files},waves=schedule(),
                sums={t:{kind:sums(t,kind) for kind in SEEDS} for t in TASKS},checker=sha(CHECK),
                seeds=SEEDS,tool=TOOL,cli=subprocess.check_output(['codex','--version'],text=True).strip(),
                steps=STEPS,processor=next(l for l in Path('/proc/cpuinfo').read_text().splitlines() if 'model name' in l))

if __name__=='__main__':
    if 'pilot' in sys.argv:
        evidence()
        with cf.ThreadPoolExecutor(3) as p:list(p.map(trial,[dict(key='pilot-'+t,task=t,arm=a,cpu=i,block=0,limit=90) for i,(t,a) in enumerate(zip(TASKS,['B','F1','A']))]))
    if 'freeze' in sys.argv:
        assert not (DATA/'trials').exists()
        write(DATA/'plan.json',manifest())
    if 'run' in sys.argv:
        m=read(DATA/'plan.json')
        now=manifest()
        now['files']={k:now['files'][k] for k in m['files']}
        assert m==now
        with cf.ThreadPoolExecutor(8) as p:
            for batch in schedule():list(p.map(trial,batch))
