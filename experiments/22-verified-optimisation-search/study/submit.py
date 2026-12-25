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

def submit():
    path=Path(sys.argv[3] if len(sys.argv)>3 else 'Solution.lean')
    src=path.read_text()
    rec.update(src=src,sha=sha(src.encode()),plan=Path('family.txt').read_text() if Path('family.txt').exists() else '')
    if re.search(r'(?m)^\s*(?:unsafe |run_cmd|axiom |elab |macro |meta |initialize |#|@\[(?!inline\]|noinline\]))|\b(?:sorry|admit|native_decide|implemented_by|extern|trustCompiler)\b',re.sub(r'--[^\n]*','',src)):
        raise ValueError('unsupported declaration or proof gap')
    match=cfg['task']=='match'
    for l in src.splitlines():
        if l.strip().startswith('import ') and set(l.split('--')[0].split()[1:])-{'Std','Spec','Fixed'}:
            raise ValueError('unsupported import')
    has_proof=match or bool(re.search(r'\b(?:theorem|lemma|def)\s+answer\b',src))
    if cfg['arm'] in ['A','C'] and not has_proof:
        raise ValueError('proof required before timing')
    if rec['route']=='family' and not (rec['plan'].strip() and has_proof):
        raise ValueError('supply family.txt and proof first')
    if cfg['arm']=='C' and rec['route']!='family':
        raise ValueError('use family route')
    with tempfile.TemporaryDirectory(dir='.') as tmp:
        d=Path(tmp)
        for f in ['Spec.olean']+(['Fixed.olean'] if match else []):
            shutil.copyfile(f,d/f)
        (d/'Solution.lean').write_text(src)
        command(d,'source',['lean','-j1','-o','Solution.olean']+
                ([] if match else ['-c','Solution.c'])+['Solution.lean'])
        if has_proof:
            n=int(rec['name']) if match else 0
            if match and n not in range(1,7):raise ValueError('use 1 through 6')
            shutil.copyfile(f'Check{n}.lean',d/'Check.lean')
            log=command(d,'proof',['lean','-j1','Check.lean'])
            rec.update(ax=[s for s in log.splitlines() if s.startswith('AX ')],proof=now())
            if match:
                print('proved through',n)
                return
        shutil.copyfile('Main.lean',d/'Main.lean')
        shutil.copyfile('Spec.c',d/'Spec.c')
        command(d,'harness',['lean','-j1','-c','Main.c','Main.lean'])
        command(d,'native',['leanc','-O3','Spec.c','Solution.c','Main.c','-o','bench'])
        rec['files']={f:sha((d/f).read_bytes()) for f in ['Spec.c','Solution.c','Main.c','bench']}
        test(d,0)
        rec['timings']=[test(d,s) for s in cfg['seeds']]
        med=[statistics.median(values) for values in zip(*rec['timings'][1:])]
        rec['score']=statistics.geometric_mean(med)
        print(rec['name'],'verified' if has_proof else 'tested','geomean ns',round(rec['score']),
              'classes',*[round(x) for x in med])

if __name__=='__main__':
    cfg=json.loads(Path('ticket.json').read_text())
    with open('.lock','w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        rec=dict(name=sys.argv[1],route=sys.argv[2] if len(sys.argv)>2 else 'single',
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
