"""Independent builds, oracle, loop checks and shuffled native measurements."""
import sys,json,time,os,csv,random
from pathlib import Path
from trial import build,execute,cpu,sha
sys.path.insert(0,'pilot')
import loop
X,Y='x86_64','aarch64'
work=Path('workers')
out=Path('results')
def variants(arch):
    arm=arch==Y
    isa='arm' if arm else 'x86'
    for lang,suffix in zip('ABCD',['rs','ll','clif','S']):
        w=work/lang
        b=w/'base'
        def file(task,name):
            return w/task/(isa+'.S' if lang=='D' else name+'.'+suffix)
        step=file('base','step')
        mp=b/(isa+'.json')
        if arm and lang in 'AC':
            yield lang+'common',[step],b/('port.control.json' if lang=='A' else 'port.arm1.json')
            step=b/('second.rs' if lang=='A' else 'step-arm.clif')
        if not arm and lang=='A':
            yield 'Aretry',[b/'second.rs'],b/'second.json'
        if arm and lang=='B':
            yield 'Bretry',[b/'port2/step.ll'],b/'port2/arm.json'
        yield lang+'base',[step],mp
        if not arm: yield lang+'single',[step,file('single','seed')],mp
        pair=[step,file('dual','seed')]
        yield lang+'dual',pair,mp
        if lang not in 'AD': continue
        if not arm: yield lang+"dualLocal",pair,mp
        if not arm and lang=='A':
            step=file('shift','step')
            mp=w/'shift/x86.json'
        live=[step,pair[1]]+[file('active','fold')]
        yield lang+'active',live,mp
        for task,prior in [('shift',pair),('tune',live)]:
            if not arm and file(task,'step').exists():
                yield lang+task,[file(task,'step'),*prior[1:]],w/task/(isa+'.json')
        old=b/('step.rs' if lang=='A' else isa+'.S')
        prior_map=b/('port.control.json' if arm and lang=='A' else isa+'.json')
        yield lang+'prior',[old,*live[1:],file('prior','publish')],prior_map
        if lang=='D' and not arm:
            live[0]=file('tune','step')
            mp=w/'tune/x86.json'
        for task in ['final','repeat','control','repeat1']:
            if not arm or task in ['final','repeat']:
                yield lang+task,live+[file(task,'publish')],mp
    yield 'ref',[Path('pilot/step.rs')],Path('pilot/'+isa+'-r.json')

def validate(exe,mp,checker=loop):
    begin=time.monotonic()
    blob=exe.read_bytes()
    raw=checker.decode(blob)[2]
    res=dict(map=str(mp),leaf=raw.hex())
    if not mp.exists():
        res.update(error='no map')
    else:
        try:
            v=checker.verify(blob,json.loads(mp.read_text()))
            assert v['sha256']==sha(exe)
            res['paths']=v['paths']
        except Exception as exc:
            res['error']=repr(exc)[:300]
    return dict(res,seconds=round(time.monotonic()-begin,5))

def runcheck(group,items):
    for arch,tag,files,mp in items:
        root=Path('build')/group/tag
        rec=build(arch,files,root)
        rec.update(tag=tag,files=list(map(str,files)))
        for pad,link in zip((0,32),rec['links']):
            exe=root/arch/f'bench{pad}'
            begin=time.monotonic()
            result=execute(exe,arch,360800,0)
            assert result.startswith('PASS ')
            link.update(oracle=result,testSeconds=round(time.monotonic()-begin,5),
                        proof=validate(exe,mp))
        print(json.dumps(rec),flush=True)

def select(group):
    for arch in (X,Y):
        for tag,files,mp in variants(arch):
            early=tag[1:] in ('base','retry','common','single','dual')
            if tag=='ref' or (group=='early')==early:
                yield arch,tag,files,mp

def sibling():
    fields=next(row for row in Path('/proc/stat').read_text().splitlines() if row.startswith('cpu14 '))
    v=list(map(int,fields.split()[1:]))
    return sum(v[:3]+v[5:8])

def times(group):
    os.sched_setaffinity(0,{6})
    records={r['tag']:r for r in map(json.loads,(out/(group+'.jsonl')).read_text().splitlines()) if r['arch']==X}
    rng=random.Random(3607)
    rows=csv.writer(sys.stdout,lineterminator='\n')
    rows.writerow('seed pad tag hash sibling_ticks dense sparse short carry error kernel'.split())
    for seed in range(360701,360710):
        for pad in rng.sample([0,32],2):
            for tag in rng.sample([*records,'dup'],len(records)+1):
                label='ref' if tag=='dup' else tag
                exe=Path('build')/group/label/X/f'bench{pad}'
                digest=sha(exe)
                assert digest==records[label]['links'][pad//32]['hash']
                ticks=sibling()
                values=dict(line.split() for line in execute(exe,X,seed,190).splitlines())
                rows.writerow([seed,pad,tag,digest,sibling()-ticks,
                               *[values[k] for k in 'dense sparse short carry error kernel'.split()]])
                sys.stdout.flush()

if __name__=='__main__':
    group=sys.argv[2]
    if sys.argv[1]=='check': runcheck(group,select(group))
    elif sys.argv[1]=='time': times(group)
