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
    mode=cfg['mode']
    t=cfg['task']
    c=(d/'Solution.c').read_text()
    m=(d/'Main.c').read_text()
    if mode:
        from probe import instrument,counters
        from rules import violations
        c,m=instrument(c,m,t)
    else:
        def insert(match):
            v=match[1]
            a=f'lean_ctor_get({v},0)' if t!='runs' else v
            b=f'+lean_array_capacity(lean_ctor_get({v},1))' if t=='partition' else ''
            live=f'+lean_array_size(lean_ctor_get({v},1))' if t=='partition' else ''
            return match[0]+f'\ndprintf(2,"%zu %zu\\n",lean_array_size({a}){live},lean_array_capacity({a}){b});'
        m,num=re.subn(r'(\w+) = l_target\([^;]*;',insert,m)
        if num!=1:raise ValueError('Use a non-inline def target with explicit arguments')
        m='extern int dprintf(int,const char *,...);\n'+m
    (d/'Sensor.c').write_text(c)
    (d/'Driver.c').write_text(m)
    seed=cfg['seeds'][0]
    command(d,'probeBuild',['leanc','-O3','Spec.c','Sensor.c','Driver.c','-o','probe'])
    start=now()
    p=subprocess.run(['./probe',str(seed)],cwd=d,text=True,capture_output=True,timeout=15)
    rec['steps'].append(['probe',start,now(),p.returncode])
    assert p.returncode==0 and [z for _,z,_ in sorted([list(map(int,l.split())) for l in p.stdout.splitlines()])]==cfg['sums'][str(seed)]
    rows=counters(p.stderr) if mode else [dict(zip(['live','slots'],map(int,l.split()),strict=True)) for l in p.stderr.splitlines()]
    flags=set()
    if mode:
        for x,n in zip(rows,cfg['lengths'],strict=True):
            flags.update(violations(x,n,x['live'] if t=='runs' else 0))
        print('Diagnostic',sorted(flags) or 'pass')
        rec['flags']=sorted(flags)
    rec['blocked']=bool(mode==2 and flags)
    rec['capacity']=[sum(x[f] for x in rows[:5]) for f in ['live','slots']]
    rec['storage']=rec['capacity'][1]<=cfg['multiplier']*rec['capacity'][0]+160
    print('Sparse live/slots',rec['capacity'],'budget',rec['storage'],'blocked',rec['blocked'])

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
