"""Compare one-stream service calls. All times stored in ns."""
import csv
import os
import json
import random
import sys
from collections import defaultdict
from functools import cache
from statistics import median, mean

from compile_grid import DATA, MATRIX, VARIANTS, bench, binary, sha

run, verify = bench.run, bench.verify
KEY = 'caller width stride mode queries left split'
SCOPES = bench.SCOPES
REF = 'idiomatic-release'


def cases(stage):
    shapes = [(769,19,2,1),(2305,4,6,0),(6143,3,1,1)]
    if stage=='fresh':
        shapes = [(641,17,2,0),(2689,5,6,1),(7169,2,1,0)]
    for w,s,q,left in shapes:
        for caller in ['early','required','audit']:
            for mode in ['scan','distinct','mixed']:
                yield caller,w,s,mode,q,left,'even'


@cache
def packets(w,s,mode,split):
    wire = verify.packets(w,s,mode)
    if split!='even':
        for i in range(6):
            tag = wire[i][:1]
            assert wire[11-i][:1]==tag
            body = wire[i][1:]+wire[11-i][1:]
            n = len(body)//4
            cut = (n//8 if split=='late' else n-n//8)*4
            wire[i],wire[11-i] = tag+body[:cut],tag+body[cut:]
    return b''.join(m.hex().encode()+b'\n' for m in wire)


def jobs(stage):
    if stage=='code':
        for w,s in [(512,16),(4095,1),(4095,16)]:
            for mode in ['scan','distinct']:
                yield 'early',w,s,mode,8 if mode=='scan' else 0,0,'even'
    elif stage in ('split','high'):
        for w,s in [(769,19),(2305,4),(6143,3)]:
            for mode in ['distinct','mixed']:
                for split in ['even','early','late']:
                    yield 'early',w,s,mode,0,0,split
    else:
        yield from cases(stage)


def labels(stage):
    if stage in ('split','high'):
        return MATRIX[:2]
    if stage=='code':
        return [v+'-'+p+suffix for p in ['release','1','3','s'] for v in VARIANTS
                for suffix in (['','-edit','-iterator','-collect'] if v=='borrowed' else ['','-edit'])]
    return MATRIX.copy()


def expected(k):
    caller,w,s,mode,q,left,_ = k
    return verify.reference(w,s,mode,q,left,caller=='audit')


def sample(stage):
    if stage=='high':
        os.environ.update(MALLOC_MMAP_THRESHOLD_='2097152',MALLOC_TRIM_THRESHOLD_='2097152')
    work = list(jobs(stage))
    names = labels(stage)
    origin = 'a' if stage in ['a','code'] else 'b'
    probes = []
    for name in names:
        v = name.split('-')[0]
        bench.RUST = binary(origin,name)
        for line in bench.CORPUS.read_text().splitlines():
            c = json.loads(line)
            trace,_ = bench.rust(v,'direct',c['caller'],c['w'],c['q'],c['left'],
                                 ('\n'.join(c['wire'])+'\n').encode(),'test')
            assert trace==c['expected'],(name,c['w'])
        for k in work:
            caller,w,s,mode,q,left,split = k
            result = bench.rust(v,'direct',caller,w,q,left,packets(w,s,mode,split),1)
            assert result[-1]==expected(k)
        probes.append([name,sha(bench.RUST),17,len(work)])
    run.save(stage+'-checks','label sha traces digests',probes)
    before = bench.cpu()
    rng = random.Random(909)
    rows = []
    for r in range(14):
        rng.shuffle(work)
        for k in work:
            caller,w,s,mode,q,left,split = k
            reps = 12 if w<1500 else 4
            rng.shuffle(names)
            for name in names:
                v = name.split('-')[0]
                bench.RUST = binary(origin,name)
                result = bench.rust(v,'direct',caller,w,q,left,packets(w,s,mode,split),reps)
                assert result[-1]==expected(k)*reps & verify.MAX
                rows.append([*k,name,r,reps,*result])
    ticks = []
    for core,after in bench.cpu().items():
        d = [a-b for a,b in zip(after,before[core])]
        ticks.append([core,sum(d),d[3],1-d[3]/sum(d)])
    run.save(stage+'-cpu','core ticks idle busy',ticks)
    run.save(stage,KEY+' label round reps '+' '.join(SCOPES)+' digest',rows)


def analyse(stage):
    keys,names = list(jobs(stage)),labels(stage)
    data = defaultdict(list)
    with (DATA/(stage+'.csv')).open() as f:
        for row in csv.DictReader(f):
            k = tuple(int(row[x]) if x in ['width','stride','queries','left']
                      else row[x] for x in KEY.split())
            name = row['label']
            assert k in keys and name in names
            reps = int(row['reps'])
            assert int(row['digest'])==expected(k)*reps & verify.MAX
            assert int(row['total'])>=sum(int(row[x]) for x in SCOPES[1:])
            for x in SCOPES:
                d = data[k,name,x]
                assert int(row['round'])==len(d)
                d.append(int(row[x])/reps)

    def summary(group,v):
        def times(label):
            return [mean(a) for a in zip(*(data[k,label,'total'][5:] for k in group),strict=True)]
        var,profile,*_ = v.split('-')
        same = 'idiomatic-'+profile
        return [*[mean(median(data[k,v,x][5:]) for k in group) for x in SCOPES],
                *run.ratio(times(v),times(REF)),*run.ratio(times(v),times(same)),
                *run.ratio(times(v),times(var+'-release'))]

    groups = defaultdict(list)
    cells = []
    for k in keys:
        caller,w,s,mode,q,left,split = k
        for g in [('all','all'),('all',mode),(caller,mode),(caller,'all')]:
            groups[g].append(k)
        for v in names:
            cells.append([*k,v,*summary([k],v)])
    header = ' label '+' '.join(SCOPES)+' ratio lo hi vs_owned lower upper vs_release low high'
    run.save(stage+'-cells',KEY+header,cells)
    rows = [[*g,len(ks),v,*summary(ks,v)] for g,ks in groups.items() for v in names]
    run.save(stage+'-mix','caller reports cases'+header,rows)
    print(stage,len(cells)*14,'timed batches verified')
    for r in rows[:len(names)]:
        print(r[3],*[round(x/1000,2) for x in r[4:7]],*[round(x,3) for x in r[11:14]])


if __name__=='__main__':
    stage = sys.argv[1]
    if '--analyse' not in sys.argv:
        sample(stage)
    analyse(stage)
