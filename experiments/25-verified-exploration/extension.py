from results25 import *
def supply(d,arm,b,i):
    if arm=='A':
        if i!=200:(d/'Candidate.lean').write_text(get(f'A{b}')['attempts'][int(i.split('-')[1])]['src'])
        return
    for f in ['Engine.lean','Engine.olean','Engine.c']:shutil.copy(WORK/'all'/f,d)
    trial=(d/'trial.py').read_text().replace("'pad.c',","'pad.c','Engine.c',")
    (d/'trial.py').write_text(trial)
    if arm=='B':
        shutil.copy(WORK/'all/Solution.lean',d/'Defs.lean')
        run(d,'lean','-j1','-o','Defs.olean','-c','Defs.c','Defs.lean')
        (d/'trial.py').write_text(trial.replace("'Engine.c',","'Engine.c','Defs.c',"))
        if i==200:return
        r=next(a for a in get(f'B{b}-checked') if i in a['ids'])
        proof=get(f'B{b}')['attempts'][r['attempt']]['src'].replace('import Solution','import Defs')
        src=proof+f'\ndef target : Kernel := {NAMES[i]}\ntheorem answer : Goal target := ok{NAMES[i]}\n'
    else:
        library(d)
        run(d,'lean','-j1','-c','Family.c','Family.lean')
        (d/'trial.py').write_text(trial.replace("'Engine.c',","'Engine.c','Family.c',"))
        src='import Family\ndef target : Kernel := '+expr(U[i])+'\n'+bind(U[i]).replace('ok'+NAMES[i],'answer').replace(NAMES[i],'target')
    (d/'Candidate.lean').write_text(src)
def extend(job):
    arm,b,cpu=job
    key=f'extend{arm}{b}'
    i=winner(ready(arm,b,300,6),b,6)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        packet(d,[(110+b,*j) for j in jobs(6,110+b)])
        supply(d,arm,b,i)
        msg="""Independent 75 second Lean optimisation extension. Work only in this folder, no outside data, networking or delegation. Time from launch via python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. In Candidate.lean try to improve the incumbent verified segmented prefix scan for a mix of retained and unique callers. Allow ANY safe ordinary Lean algorithm including leaving the existing implementation space. Reuse the supplied proofs or write new ones. Keep target : Kernel and theorem answer : Goal target. No sorry, axioms, foreign code, metaprogramming or native_decide. Edit only Candidate.lean and own scratch files. Run python3 trial.py after every attempt. Only recorded verified candidates count. Jobs are seed,length,reset pattern (0 none,1 rare,2 frequent,3 clustered),retained,4x spare,repetitions. Minimise geometric mean ns relative to starter across jobs. Tool prints starter then target. Only 75 seconds. Submit early."""
        src=(d/'Candidate.lean').read_text()
        r=session(d,key,msg,cpu,75,['Candidate.lean'])
        r.update(incumbent=i,src=src,attempts=[json.loads(l) for l in (d/'attempts').read_text().splitlines()] if (d/'attempts').exists() else [])
        write(DATA/(key+'.json.gz'),r)
        print(key,r['status'],len(r['attempts']),flush=True)
def wave(seq):
    with cf.ThreadPoolExecutor(6) as p:list(p.map(extend,[(arm,b,cpu) for cpu,(arm,b) in enumerate(seq)]))
if __name__=='__main__':
    wave(list(it.product('CD',[1,2,3])))
    wave(list(it.product('AB',[1,2,3])))
