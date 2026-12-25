"""Run from a ticket directory. Keep every attempt, including incomplete ones."""
import time, subprocess, json, sys, os, re, hashlib, statistics, shutil, tempfile, fcntl
from pathlib import Path

def sha(b):
    return hashlib.sha256(b).hexdigest()

def now():
    return round(time.monotonic()-cfg['origin'],5)

def command(d, name, args):
    start=now()
    p=subprocess.run(args,cwd=d,env=dict(os.environ,LEAN_PATH='.'),
                     timeout=30,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    rec['steps'].append([name,start,now(),p.returncode])
    if p.returncode or (name=='proof' and not p.stdout.endswith('ACCEPT\n')):
        raise ValueError(name+' failed\n'+p.stdout[-1600:])
    return p.stdout

def test(d,seed):
    p=command(d,'edge' if not seed else 'time',['./bench',str(seed)]+([] if seed else ['small']))
    rows=sorted([list(map(int,l.split())) for l in p.splitlines()])
    if [(i,z) for i,z,dt in rows]!=list(enumerate(cfg['sums'][str(seed)])):
        raise ValueError('wrong output, seed '+str(seed))
    return [dt for i,z,dt in rows]

def record():
    with open('attempts.jsonl','a') as f:
        print(json.dumps(rec,ensure_ascii=False),file=f)

def diagnostic(d):
    rec['blocked']=False
    if not cfg['mode']:return
    import meter
    t=cfg['task']
    (d/'Driver.c').write_text(meter.driver((d/'Main.c').read_text(),t))
    command(d,'probeBuild',['leanc','-O3','Spec.c','Solution.c','Driver.c',str(Path('Meter.c').absolute()),*meter.WRAP,'-o','probe'])
    rec['flags']=[]
    for seed in [0,cfg['seeds'][0]]:
        start=now()
        p=subprocess.run(['./probe',str(seed)],cwd=d,text=True,capture_output=True,timeout=15)
        rec['steps'].append(['probe',start,now(),p.returncode])
        assert p.returncode==0 and [int(l.split()[1]) for l in p.stdout.splitlines()]==cfg['sums'][str(seed)]
        rows=meter.counters(p.stderr)
        dims=cfg['dims'][str(seed)]
        assert [x['live'] for x in rows]==[r for n,r in dims]
        flags=meter.flags(t,rows,[n for n,r in dims])
        if flags:
            print('Resource warning, seed',seed,'violations',len(flags),'first (call,unit,used,limit)',flags[:2])
            rec['flags'].extend([[seed,*f] for f in flags])
    rec['blocked']=bool(cfg['mode']==2 and rec['flags'])
    print('Sampled resource check', 'failed' if rec['flags'] else 'passed','blocked',rec['blocked'])

def submit():
    path=Path('Solution.lean')
    src=path.read_text()
    rec.update(src=src,sha=sha(src.encode()))
    if re.search(r'(?m)^\s*(?:unsafe |run_cmd|axiom |elab |macro |meta |initialize |#|@\[(?!inline\]|noinline\]))|\b(?:sorry|admit|native_decide|implemented_by|extern|trustCompiler)\b',re.sub(r'--[^\n]*','',src)):
        raise ValueError('unsupported declaration or proof gap')
    for l in src.splitlines():
        if l.strip().startswith('import ') and set(l.split('--')[0].split()[1:])-{'Std','Spec'}:
            raise ValueError('unsupported import')
    has_proof=bool(re.search(r'\b(?:theorem|lemma|def)\s+answer\b',src))
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        d=Path(tmp)
        for f in ['Spec.olean']:
            shutil.copyfile(f,d/f)
        (d/'Solution.lean').write_text(src)
        command(d,'source',['lean','-j1','-o','Solution.olean']+
                ['-c','Solution.c']+['Solution.lean'])
        if has_proof:
            shutil.copyfile('Check.lean',d/'Check.lean')
            log=command(d,'proof',['lean','-j1','Check.lean'])
            rec.update(ax=[s for s in log.splitlines() if s.startswith('AX ')],proof=now())
        shutil.copyfile('Main.lean',d/'Main.lean')
        shutil.copyfile('Spec.c',d/'Spec.c')
        command(d,'harness',['lean','-j1','-c','Main.c','Main.lean'])
        command(d,'native',['leanc','-O3','Spec.c','Solution.c','Main.c','-o','bench'])
        rec['files']={f:sha((d/f).read_bytes()) for f in ['Spec.c','Solution.c','Main.c','bench']}
        test(d,0)
        rec['timings']=[test(d,s) for s in cfg['seeds']]
        med=[statistics.median(values) for values in zip(*rec['timings'][1:])]
        rec['score']=statistics.geometric_mean(med)
        diagnostic(d)
        print(rec['name'],'verified' if has_proof else 'tested','geomean ns',round(rec['score']),
              'classes',*[round(x) for x in med])

if __name__=='__main__':
    cfg=json.loads(Path('ticket.json').read_text())
    cfg['origin']=float(Path('origin').read_text())
    with open('.lock','w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        rec=dict(name=sys.argv[1],
                 start=now(),steps=[])
        try:
            submit()
            rec['ok']=True
        except Exception as e:
            print(str(e))
            rec.update(ok=False,error=str(e)[:1800])
        rec['end']=now()
        record()
        print('elapsed',round(rec['end'],2),'remaining',round(cfg['limit']-rec['end'],2),flush=True)
        sys.exit(int(not rec['ok']))
