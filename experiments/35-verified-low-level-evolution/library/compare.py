"""Summarise independent complete checks. Keep worker and caller coverage separate."""
from pathlib import Path
from statistics import median
import json

def load(name):
    rows=[json.loads(line) for line in Path('evidence',name+'.jsonl').read_text().splitlines()]
    return rows

for name in ['search','search-carry','evolution']:
    data=load(name)
    failures=[(r[0],r[1],r[2]) for r in data if r[-2]!='ok']
    print(name,len(data),'checks',len(failures),'incomplete',failures)
    for sym in ('poly','vmadd','add_into'):
        times=[r[-1] for r in data if r[2]==sym]
        if times: print(sym,'median',median(times),'s, sum',round(sum(times),3))

def seconds(dir,prefix=''):
    return float((dir/(prefix+'end')).read_text())-float((dir/(prefix+'start')).read_text())

for lang in 'AB':
    d=Path(lang)
    times=[float((d/'base.time').read_text())-float((d/'base.start').read_text())]
    times.extend(seconds(d/'continuous',p) for p in ('','shift.','madd.','layout.'))
    times.append(seconds(d/'caller'))
    print(lang,[round(t,2) for t in times], [round(sum(times[:i+1]),2) for i in range(len(times))])
    for p in ['deferred','repeat','replica']:
        print(p,round(seconds(d/p),2))
