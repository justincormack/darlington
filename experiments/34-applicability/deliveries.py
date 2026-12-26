"""Freeze the observed deadlines before checkout loses file timestamps."""
from rules import *
import time, sys

target = set(load('score/targets.json'))
actual = links()
truth = load('data/truth.json')
w = load('data/witnesses.json')
replay = load('data/replay.json')
mods = {n:Module(n) for n in MAIN}
assert actual == replay['links']

def audit(changes):
    for site, proof in changes.items():
        m = mods[site.split('.')[0]]
        _, args, binding = m.generate(site,proof,actual)
        op,p,label = truth[site]
        assert label == 'yes' and args == ['runA' if op=='pack' else 'runB',1,p]
    return sorted(changes)

def heuristic(sites):
    return sorted(k for k in sites if (truth[k][0]=='pack' and truth[k][1]!=1)
                  or (truth[k][0]=='update' and truth[k][1]==0))

def times(path):
    start = float((path/'start.txt').read_text())
    return {f.name: round(f.stat().st_mtime-start,4) for f in path.glob('*')
            if f.is_file() and f.name not in ('input.json','start.txt')}

def save(path, data):
    Path(path).write_text(json.dumps(data,indent=1)+'\n')

plans = dict(unchanged=[],all=audit(w),screen=sorted(target),heuristic=heuristic(w))
for route, record in replay['routes'].items():
    plans[route] = heuristic([s for s,_,_ in record['outputs']])
    print(route, 'missed', sorted(target-set(plans[route])))
for phase in ('trials','construction'):
    arms = (['named','function','library','shortlist','direct'] if phase=='trials'
            else ['D','E','A'])
    if phase == 'construction' and '--trials' in sys.argv:
        break
    log = 'data/'+phase+'.json'
    if '--capture' in sys.argv and not Path(log).exists():
        save(log,{arm:times(Path(phase)/arm) for arm in arms})
    clock = load(log)
    for arm in arms:
        path = Path(phase)/arm
        if phase == 'construction':
            path /= 'use'
            if '--capture' in sys.argv and 'use' not in clock[arm]:
                clock[arm]['use'] = times(path)
                save(log,clock)
            stamps = clock[arm]['use']
        else:
            stamps = clock[arm]
        print(arm, stamps)
        for t in (30,60,120):
            changes = {}
            for name,at in sorted(stamps.items(),key=lambda x:x[1]):
                if (name=='final.json' or (name.startswith('step') and name.endswith('.json'))) and at<=t:
                    changes = load(path/name)
            plans[arm+str(t)] = audit(changes)
        print(arm,len(plans[arm+'120']), 'missing',sorted(target-set(plans[arm+'120'])))
if '--trials' not in sys.argv:
    save('data/plans.json',plans)
