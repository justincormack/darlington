"""Summarize the shuffled paired samples without dropping noisy blocks."""
import csv
import json
from pathlib import Path
from statistics import median
from evaluate import MIX, TRUTH, classify

def load(name):
    return json.loads(Path(name+'.json').read_text())

def raw(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))

def group(s):
    op,p,_ = TRUTH[s]
    return ('A' if op=='pack' else 'B')+str(p)

freeze = load('freeze')
assert freeze['sites'] == MIX
classes = sorted(set(map(group,MIX)))
times, rss = {}, {}
for row in raw('whole'):
    key = row['name'], int(row['link']), int(row['pair'])
    ns = list(map(int,row['sites_ns'].split()))
    assert len(ns) == len(MIX) and sum(ns) == int(row['ns'])
    times[key] = {'mix': sum(ns), **{c:sum(t for t,s in zip(ns,MIX) if group(s)==c)
                                   for c in classes}}
    rss[key] = int(row['kib'])

def stats(name, ref, c):
    vals = []
    for link in (1,2):
        pairs = [(times[ref,link,i][c],times[name,link,i][c]) for i in range(1,11)]
        ms = median((x-y)/1e6 for x,y in pairs[:9])
        ratio = median(y/x for x,y in pairs[:9])
        vals.append((ratio, ms, pairs[-1][1]/pairs[-1][0],rss[name,link,10]))
    return [classify(vals[0][0], vals[1][0]), *vals[0], *vals[1]]

with open('summary.csv','w') as out:
    w = csv.writer(out,lineterminator='\n')
    w.writerow('plan arm reference class warm_result ratio1 saved_ms1 fresh1 fresh_kib1 ratio2 saved_ms2 fresh2 fresh_kib2'.split())
    for label,name in freeze['aliases'].items():
        for ref in ['base', 'screen']:
            for c in ['mix',*classes]:
                w.writerow([label,name,ref,c,*stats(name,ref,c)])
for name in freeze['plans']:
    def pair(ref, c):
        v = stats(name,ref,c)
        return f'{v[1]:.3f}/{v[5]:.3f} {v[0]}'
    v = stats(name,'base','mix')
    print(name, pair('base','mix'), 'gain ms', round(v[2],3),round(v[6],3),
          'fresh', round(v[3],3),round(v[7],3),'rss',v[4],v[8],
          'vs screen',pair('screen','mix'))
    print(' | '.join(pair('base',c) for c in classes))
for name in ('screen','individual','whole'):
    r = raw(name)
    log = load(name)
    print(name,len(r),sum(int(i['sibling_ticks'])>0 for i in r),
          log['utc'],log['wall_s'],log['cpu_s'])
print('baseline ms',*[median(times['base',link,i]['mix']/1e6 for i in range(1,10)) for link in (1,2)])
print('base rss',rss['base',1,10],rss['base',2,10])
for row in load('whole')['size'].splitlines():
    if row.startswith('.text') or ' :' in row:
        print(row)

with open('sites.csv','w') as out:
    w = csv.writer(out,lineterminator='\n')
    w.writerow('phase site class arm warm_result ratio1 ratio2 fresh1 fresh2 quiet_result quiet1 quiet2'.split())
    for phase in ('screen','individual'):
        rows = raw(phase)
        for name,(x,y,result) in load(phase)['summary'].items():
            site = name.removeprefix('same.')
            def ratios(mode, quiet=False):
                return [median(int(r['new_ns']) / int(r['base_ns']) for r in rows
                               if r['link']==link and r['name']==name and r['mode']==mode
                               and (not quiet or r['sibling_ticks']=='0'))
                        for link in ('1','2')]
            assert [x,y] == ratios('warm')
            q = ratios('warm',True)
            w.writerow([phase,site,group(site),'change' if site==name else 'identical',
                        result,x,y,*ratios('fresh'),classify(*q),*q])
