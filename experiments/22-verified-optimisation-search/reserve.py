"""Independent replay. Verify training identities and build the frozen reserve harness."""
import json
import re
import concurrent.futures
import sys
from tempfile import TemporaryDirectory

from tickets import *
from inspect_study import ids,read,screen,attempts
from workers import identify

OUT=WORK/'scored'
REPLAY=DATA/'replay'
PADS=[0,16,32,48]


def path_for(k,i):
    return OUT/f'{k}-{i}'


def metadata(k):
    return json.loads((REPLAY/(k+'.json')).read_bytes())


def replay_inputs(task):
    d=OUT/'inputs'/task
    d.mkdir(exist_ok=True,parents=True)
    prepare(d,'compact' if task=='match' else task)
    if task=='match':
        (d/'Fixed.lean').write_text(fixed())
        run(d,['lean','-j1','-o','Fixed.olean','Fixed.lean'])
    else:
        (d/'Main.lean').write_text(harness(task,'reserve'))
        for pad in PADS:
            (d/f'pad{pad}.c').write_text(
                f'__asm__(".text\\n.balign 16\\n.global layout_pad\\nlayout_pad:\\n.fill {pad},1,0x90");\n')
            run(d,['leanc','-O3','-c',f'pad{pad}.c','-o',f'pad{pad}.o'])
        run(d,['leanc','-O3','-c','Spec.c','-o','Spec.o'])


def inlined(d):
    # In 1A/8 the linker drops the standalone entry point. Include the
    # caller containing the inlined body in this fingerprint only.
    syms={}
    for line in run(d,['nm','-S','--defined-only','bench'])[0].stdout.splitlines():
        if line.split()[-1] not in ('l_pairLoop___redArg','l_Pilot_trial'):continue
        addr,n,_,sym=line.split()
        dump=run(d,['objdump','-d','--no-show-raw-insn','-Mintel','--disassemble='+sym,'bench'])[0].stdout
        lines=[]
        for asm in re.findall(r'^\s*[0-9a-f]+:\s+(.+)',dump,re.M):
            asm=re.sub(r'\b[0-9a-f]+ (?=<)','',asm)
            lines.append(' '.join(re.sub(r'\[rip[+-]0x[0-9a-f]+\]','[rip]',asm).split()))
        assert lines
        syms[sym]=dict(start=int(addr,16),size=int(n,16),instructions=len(lines),hash=digest('\n'.join(lines)))
    assert len(syms)==2
    return dict(symbols=syms,bytes=sum(v['size'] for v in syms.values()),
                worker=digest(json.dumps({k:v['hash'] for k,v in syms.items()},sort_keys=True)))


def link(d,task,pad):
    base=OUT/'inputs'/task
    name='bench' if not pad else f'bench{pad}'
    run(d,['leanc','-O3',str(base/'Spec.o'),str(base/f'pad{pad}.o'),'-Wl,-u,layout_pad',
           'Solution.o','Main.o','-o',name])
    path=d/name
    files={'bench':digest(path.read_bytes()),'Solution.c':digest((d/'Solution.c').read_bytes())}
    if pad==0:
        w=inlined(d) if d.name=='1Acompact-8' else identify(d,files)
    else:
        with TemporaryDirectory(dir=d) as sub:
            tmp=Path(sub)
            os.link(path,tmp/'bench')
            os.link(d/'Solution.c',tmp/'Solution.c')
            w=inlined(tmp) if d.name=='1Acompact-8' else identify(tmp,files)
    return dict(bench=files['bench'],text=int(run(d,['size',name])[0].stdout.splitlines()[1].split()[0]),**w)


def check_one(k,i,a,task):
    start=time.monotonic()
    d=path_for(k,i)
    d.mkdir(exist_ok=True)
    base=OUT/'inputs'/task
    assert digest(a['src'])==a['sha']
    for f in (['Spec.olean','Fixed.olean'] if task=='match' else ['Spec.olean','Spec.c','Main.lean']):
        shutil.copyfile(base/f,d/f)
    (d/'Solution.lean').write_text(a['src'])
    _,src_s=run(d,['lean','-j1','-o','Solution.olean']+
                ([] if task=='match' else ['-c','Solution.c'])+['Solution.lean'])
    row=dict(id=k,i=i,sha=a['sha'],source_s=src_s,proof_s=0)
    if a.get('proof'):
        (d/'Check.lean').write_text(proof_check(int(a['name'])) if task=='match' else checker())
        p,row['proof_s']=run(d,['lean','-j1','Check.lean'])
        assert p.stdout.endswith('ACCEPT\n')
        row['ax']=[l for l in p.stdout.splitlines() if l.startswith('AX ')]
        assert row['ax']==a['ax'],(k,i)
        row['edges']=[json.loads(l[5:]) for l in p.stdout.splitlines() if l.startswith('EDGE ')]
    if task!='match':
        row['c']=digest((d/'Solution.c').read_bytes())
        if a.get('files'):
            assert row['c']==a['files']['Solution.c'] and digest((d/'Spec.c').read_bytes())==a['files']['Spec.c'],(k,i,'C mismatch')
        _,row['harness_s']=run(d,['lean','-j1','-c','Main.c','Main.lean'])
        c=(d/'Main.c').read_text()
        if (k,i)==('1Acompact',8):
            # Explicit inline. The fast path calls pairLoop then joins the
            # same timed continuation as the fallback. Check the inspected C.
            assert digest(c)=='08ce0bd7c57eb17ccb5be8ee1783301e2d1c14cf8855e378e51bd6cb35f8203c'
        else:
            assert re.search(r'= lean_io_mono_nanos_now\(\);\s*\w+ = l_target\(.*?\);[^{}]*?= lean_io_mono_nanos_now\(\);', c),(k,i)
        row['driver']=digest(c)
        t=time.monotonic()
        for m in ['Solution','Main']:
            run(d,['leanc','-O3','-c',m+'.c','-o',m+'.o'])
        row['linked']=link(d,task,0)
        row['native_s']=time.monotonic()-t
    row['wall']=time.monotonic()-start
    return row


def replay_job(k):
    dest=REPLAY/(k+'.json')
    if dest.exists():return
    if k in TASKS:
        src=baseline(k)
        # The two baselines passed calibration, also check them here.
        r=dict(task=k,attempts=[dict(src=src,sha=digest(src),proof=True,ok=True,
               ax=json.loads((DATA/'controls.json').read_text())['tasks'][k]['tests']['baseline']['axioms'],end=0)],limit=0)
    else:
        r=read(k)
        assert not r['changed']
    rows={}
    for i,a in attempts(r):
        rows[i]=check_one(k,i,a,r['task'])
    dest.write_text(json.dumps(rows,sort_keys=True)+'\n')
    print(time.strftime('%T'),k,len(rows),flush=True)


def replay(keys,parallel=5):
    REPLAY.mkdir(exist_ok=True)
    for t in (*TASKS,'match'):replay_inputs(t)
    with concurrent.futures.ThreadPoolExecutor(parallel) as pool:
        jobs={k:pool.submit(replay_job,k) for k in keys}
        for k,job in jobs.items():
            try:job.result()
            except Exception as err:
                print('ERROR',k,str(err)[:500],flush=True)
    for job in jobs.values():job.result()


if __name__=='__main__':
    replay(sys.argv[1:] or [*TASKS,*ids(),*ids(True)])
