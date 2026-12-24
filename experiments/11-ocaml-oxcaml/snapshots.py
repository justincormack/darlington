"""Check every post-update old grid via an instrumented opaque observer."""
import json
from tools11 import WORK,save,run,sha
from replay11 import evidence
from service import build


def initial(i):
    mask=(1<<64)-1
    if i%127<2:
        return mask-i%127
    return (i*6364136223846793005+1442695040888963407)&mask


def snapshots(pairs):
    rows=[]
    for a,s in pairs:
        label,source,binary,*_=build(a,s,'snapshots')
        exe=WORK/label/'grid'
        count=0
        for case in evidence.oracle.ORIGINAL:
            if case['caller']!='required':
                continue
            for k in ('pair','material'):
                line=str(case['w'])+' '+' '.join(case['wire'])+'\n'
                cmd=[exe,'trace',k,'required',str(case['q']),str(case['left']),'direct']
                p=run(cmd,stdin=line)
                assert json.loads(p.stdout)==case['expected']
                previous=[[initial(i) for i in range(case['w']*8)]]
                previous.extend(row[2] for row in case['expected'][0][:-1])
                assert list(map(json.loads,p.stderr.splitlines()))==previous
                count+=len(previous)
        rows.append([label,source,binary,count])
    save('snapshots','label source binary grids',rows)
