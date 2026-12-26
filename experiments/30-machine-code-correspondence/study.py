"""Experiment 30, isolated CLI author sessions. Launch incurs inference."""
from pathlib import Path
import sys, os, concurrent.futures, random, shutil, tempfile, time, resource, subprocess
ROOT=Path(__file__).resolve().parent
W=ROOT.parents[1]/'.lake/e30'
D=ROOT/'data'
P=ROOT.parent/'29-portable-verification/compact'
os.environ['W']=str(W)
sys.path.insert(0,str(ROOT.parent/'23-property-discovery'))
from session import read,write,table,sha,session,records

groups={'pilot':'packed dword AD1','asm':'AD2','index':'HD2','ptr':'f261bc cc9a50',
        'asm3':'AD3','ir':'MD1 MD2 MD3','h':'HD1 HD3','a':'06d72e f7bb13 a52017 d47fed 9874dd',
        'a3':'0aa52f e5a6a2','b':'09f6b5 47351a 0c4b48 b14b0b 08ebdd 920188 9b05d2 6ebb06 f9c282',
        'c':'a39d89 9b9a40 fc4c52 5579a2 4fe907'}
held=list(groups)[4:]
order=['asm','index','ptr']
def seen(j,s):
    i=int(j[1])-1
    return ['pilot']+(order[i:]+order[:i])[:s]
routes={'T':'Use instruction templates: parameterised idioms or sequences with explicit operand, effect and control constraints. Shared subtemplates and symbolic assertions allowed.',
        'D':'Use data flow: derive symbolic values from definitions and uses, track registers, memory and flag effects. Allow equivalent schedules or register renaming. Small local idioms allowed.'}
jobs=[r+str(b) for b in range(1,4) for r in routes]
cpus=dict(zip(jobs,random.Random(3001).sample(range(6),6)))
def archive(j,s):
    return D/f'{j}-{s}.json.gz'
def packet(d,j,s):
    for f in ['kit.py','task.md','left.py']:
        shutil.copy(ROOT/f,d)
    for f in ['blocks','assembly']:
        shutil.copy(P/(f+'.py'),d/(f+'.txt'))
    for g in seen(j,s):
        for i in groups[g].split():
            for pad in (0,32):
                k=i+'.'+str(pad)
                shutil.copyfile(W/'links'/k,d/k)
                shutil.copyfile(W/'hints'/k,d/(k+'.json'))
    if s:
        (d/'checker.py').write_text(read(archive(j,s-1))['watched'].get('checker.py',''))
def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime
def launch(arg):
    j,s=arg
    limit=[600,180,180,180][s]
    f=archive(j,s)
    if f.exists():return
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        t0=time.monotonic()
        packet(d,j,s)
        (d/'limit').write_text(str(limit))
        prep=time.monotonic()-t0
        msg=f'Read task.md now. {routes[j[0]]} Hard deadline {limit}s wall since launch. '
        if s:
            msg+=f'Your prior checker.py is here. Repair and generalise it with the newly released cases {groups[seen(j,s)[-1]]}. Preserve earlier cases, test all. Only checker.py retained. Budget is tight, make changes promptly.'
        else:
            msg+='Build the initial checker on the public cases and generalise for unknown lowerings. Only checker.py retained. Test and finish once ready, no waiting.'
        c=cpu()
        a=session(d,f'{j}-{s}',msg,cpus[j],limit,['checker.py'])
        a.update(prep=prep,child_cpu=cpu()-c)
        write(f,a)
        print(j,s,a['status'],a['elapsed'],len(a['watched'].get('checker.py','')),a['changed'],flush=True)
        assert a['thread'] and a['status'] in (0,-9)
def freeze():
    rng=random.Random(30021)
    reps={g:rng.choice(sorted(groups[g].split())) for g in held}
    ids=sorted(v for group in groups.values() for v in group.split())
    assert len(ids)==len(set(ids))==34
    hashes={k:[sha((W/g/k).read_bytes()) for g in ['links','hints']] for i in ids for k in (i+'.0',i+'.32')}
    write(D/'registration.json',dict(reps=reps,groups=groups,held=held,cpus=cpus,hashes=hashes,
          prompts=routes,cli=subprocess.check_output(['codex','--version'],text=True),initial={f:sha((ROOT/f).read_bytes()) for f in ['study.py','kit.py','task.md','left.py']}))
    print(reps)
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    else:
        s=int(sys.argv[1])
        with concurrent.futures.ProcessPoolExecutor(6) as pool:
            list(pool.map(launch,[(j,s) for j in jobs]))
