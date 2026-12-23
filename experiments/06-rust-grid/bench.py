"""Compare complete services on identical wire workloads in shuffled rounds."""
import json
import random
import subprocess
import sys
from collections import defaultdict
from functools import cache
from statistics import median,mean

from builds import HERE,DATA,P,run
from corpus import CORPUS,verify
from build import sha,CPU

RUST = HERE/'target/release/activity-grid'
KEY = 'source caller width stride mode queries left'
SCOPES = 'total setup update report query archive release'.split()


def build(stage):
    run.P=P/'lean'
    lean=run.build(stage+'-lean')
    subprocess.run(['cargo','build','-vv','--release','--offline','--locked'],cwd=HERE,
                   check=True,stderr=(P/(stage+'-build.log')).open('w'))
    with (DATA/(stage+'-binaries.csv')).open('w') as f:
        f.write('name,sha256,bytes,cpu\n')
        for name,path in [('rust',RUST),('lean',lean)]:
            f.write(f'{name},{sha(path)},{path.stat().st_size},{CPU}\n')
            (P/(stage+'-'+name+'.asm')).write_text(run.output('objdump','-Cd',path))
    return lean


def rust(variant,source,caller,w,q,left,wire,count):
    p=subprocess.run([RUST,variant,source,caller,str(w),str(q),str(left),str(count)],
                     input=wire,capture_output=True,check=True)
    if count=='test':
        lines=[json.loads(s) for s in p.stdout.splitlines()]
        return [lines[:6],*lines[6:]],int(p.stderr)
    return list(map(int,p.stdout.split()))


def check(variants,stage):
    probes=[]
    for i,line in enumerate(CORPUS.read_text().splitlines()):
        case=json.loads(line)
        for source in ['direct','checkpoint']:
            for variant in variants:
                trace,copies=rust(variant,source,case['caller'],case['w'],case['q'],case['left'],
                                  ('\n'.join(case['wire'])+'\n').encode(),'test')
                assert trace==case['expected'],(i,variant,source)
                probes.append([i,source,variant,case['caller'],copies])
    run.save(stage+'-traces','case source variant caller replacements',probes)
    print(len(probes),'full traces passed',flush=True)


def jobs(stage):
    if stage=='fresh':
        for w,s,q in [(257,13,4),(1536,5,7),(8191,2,3)]:
            for left in [0,1]:
                for caller in ['early','audit']:
                    for mode in ['scan','mixed']:
                        for source in ['direct','checkpoint']:
                            yield source,caller,str(w),str(s),mode,str(q),str(left)
        return
    cases=set()
    for old in ['baseline','external','queries','audit','held-scan','held-mixed']:
        for layout,kind,caller,*cell in run.jobs(old):
            if layout=='tight':
                for source in ['direct','checkpoint']:
                    cases.add((source,caller,*cell))
    yield from sorted(cases)


@cache
def wire(w,s,mode):
    return b''.join(m.hex().encode()+b'\n' for m in verify.packets(int(w),int(s),mode))


def lean_args(k):
    source,caller,w,s,mode,q,left=k
    return ['tight' if source=='direct' else 'packTight','current' if mode=='scan' else 'snapshot',
            caller,w,s,mode,q,left]


def cpu():
    return {line.split()[0]:list(map(int,line.split()[1:9])) for line in
            run.Path('/proc/stat').read_text().splitlines() if line.startswith('cpu')}


def sample(stage,variants):
    lean=build(stage)
    check(variants,stage)
    cases=list(jobs(stage))
    expected={}
    for k in cases:
        _,caller,w,s,mode,q,left=k
        wire(w,s,mode)
        expected[k]=verify.reference(int(w),int(s),mode,int(q),int(left),caller=='audit')
        assert run.output(lean,*lean_args(k),'test').strip()=='pass'
    print(len(cases),'Lean cases passed',flush=True)
    before=cpu()
    rows=[]
    rng=random.Random(606)
    for r in range(14):
        rng.shuffle(cases)
        for k in cases:
            source,caller,w,s,mode,q,left=k
            reps=12 if int(w)<1500 else 4
            names=['lean',*variants]
            rng.shuffle(names)
            for v in names:
                if v=='lean':
                    values=list(map(int,run.output(lean,*lean_args(k),str(reps)).split()))
                else:
                    values=rust(v,source,caller,w,q,left,wire(w,s,mode),reps)
                assert len(values)==8 and values[-1]==(expected[k]*reps)&verify.MAX,(k,v)
                rows.append([*k,v,r,reps,*values])
    ticks=[]
    for core,after in cpu().items():
        d=[a-b for a,b in zip(after,before[core])]
        ticks.append([core,sum(d),d[3],1-d[3]/sum(d)])
    run.save(stage+'-cpu','core ticks idle busy',ticks)
    run.save(stage,KEY+' variant round reps '+' '.join(SCOPES)+' digest',rows)


def analyse(stage,variants):
    d=defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        for row in run.csv.DictReader(f):
            key=tuple(row[k] for k in KEY.split())
            for scope in SCOPES:
                x=d[key,row['variant'],scope]
                assert int(row['round'])==len(x)
                x.append(int(row[scope])/int(row['reps']))
    cells=[]
    groups=defaultdict(list)
    for k in jobs(stage):
        groups[k[0],k[1],'scan' if k[4]=='scan' else 'external'].append(k)
        for v in ['lean',*variants]:
            cells.append([*k,v,*[median(d[k,v,a][5:]) for a in SCOPES],
                          *run.ratio(d[k,v,'total'][5:],d[k,'lean','total'][5:])])
    run.save(stage+'-cells',KEY+' variant '+' '.join(SCOPES)+' vs_lean lo hi',cells)
    mix=[]
    comparisons=[]
    for group,cases in sorted(groups.items()):
        def times(v):
            return [mean(a) for a in zip(*(d[k,v,'total'][5:] for k in cases),strict=True)]
        if 'idiomatic' in variants:
            for a,b in [('native','matched'),('seen','native'),('idiomatic','seen'),
                        ('idiomatic','native'),('idiomatic','matched')]:
                comparisons.append([*group,a,b,*run.ratio(times(a),times(b))])
        for v in ['lean',*variants]:
            values=[mean(median(d[k,v,a][5:]) for k in cases) for a in SCOPES]
            mix.append([*group,v,len(cases),*values,*run.ratio(times(v),times('lean')),
                        *run.ratio(times(v),times('matched'))])
    if comparisons:
        run.save(stage+'-pairs','source caller reports a b ratio lo hi',comparisons)
    run.save(stage+'-mix','source caller reports variant cases '+' '.join(SCOPES)+
             ' vs_lean lo hi vs_matched lower upper',mix)


if __name__=='__main__':
    stage=sys.argv[1]
    variants={'matched':['matched'],'idiomatic':['matched','native','seen','idiomatic'],
              'fresh':['matched','native','seen','idiomatic']}[stage]
    if '--analyse' not in sys.argv:
        sample(stage,variants)
    analyse(stage,variants)
