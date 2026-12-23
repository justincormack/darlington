"""Score the frozen choices without modifying them after final evaluation."""
import json
import sys
from collections import defaultdict

from compile_grid import DATA, MATRIX, bench, binary, sha
from rank import read
from study import analyse, expected


def linked():
    from placement import rectangles
    rows = []
    for stage in ['a','b']:
        for rec in read(stage+'-checks'):
            v = rec['label']
            if v.split('-')[1] not in ['release','3']:
                continue
            exe = binary(stage,v)
            assert sha(exe)==rec['sha']
            start,loop,_ = rectangles(exe)
            rows.append([stage,v,start,loop,loop%64])
    bench.run.save('locations','stage label start first_paddq offset',rows)


def score():
    for stage in ['a','code','split','high','b','fresh']:
        analyse(stage)
    placement = read('placement')
    assert len(placement)==140
    for r in placement:
        width = int(r['width'])
        stride,q = {2305:(4,6),4095:(1,8)}[width]
        digest = expected(('early',width,stride,'scan',q,0,'even'))
        assert int(r['digest'])==int(r['reps'])*digest & bench.verify.MAX
        assert r['same_ops']=='True'
    timed = {r['label']:r['sha'] for r in read('b-checks')}
    for stage in ['fresh','split','high']:
        for r in read(stage+'-checks'):
            assert timed[r['label']]==r['sha']
    for stage in ['a','b']:
        tested = {r['label']:r['sha'] for r in read(('code' if stage=='a' else 'b')+'-checks')}
        for r in read(stage+'-emit'):
            assert r['timed_sha']==tested[r['label']]
        for r in read(stage+'-rank'):
            assert (r['qualifies']=='True')==(bool(r['hi']) and float(r['hi'])<=1.05)
    # Reception legitimately allocates packet buffers. Compare equal deliveries
    # across profiles, then vary the split instead of requiring constant bytes.
    traffic = defaultdict(set)
    for r in read('b-alloc'):
        key = (r['label'].split('-')[0],r['width'],r['mode'],r['split'])
        traffic[key].add((r['requests'],r['bytes'],r['peak']))
    assert len(traffic)==36 and all(len(x)==1 for x in traffic.values())
    assert len({next(iter(traffic['borrowed','6143','mixed',s]))[1]
                for s in ['early','even','late']})==3
    reuse = json.loads((DATA/'replay.json').read_text())
    for name,old in reuse['resident']['files'].items():
        new = reuse['recycled']['files'][name]
        if name.endswith('.olean') or name=='oracle':
            assert new==old
        else:
            assert old[0]!=new[0]
    choices = {'owned-original':'idiomatic-release','owned-revised':'idiomatic-3',
               'build-both':'borrowed-3','speed-both':'borrowed-release'}
    rows = []
    for stage in ['b','fresh']:
        groups = defaultdict(dict)
        for r in read(stage+'-mix'):
            groups[r['caller'],r['reports']][r['label']] = r
        for g,results in groups.items():
            assert set(results)==set(MATRIX)
            best = min(results,key=lambda v:float(results[v]['total']))
            for policy,label in choices.items():
                r = results[label]
                regret = float(r['total'])/float(results[best]['total'])-1
                rows.append([stage,*g,policy,label,r['total'],best,regret,
                             r['ratio'],r['lo'],r['hi']])
    bench.run.save('decisions','stage caller reports policy label ns fastest regret ratio lo hi',rows)


if __name__=='__main__':
    if "--linked" in sys.argv:
        linked()
    score()
