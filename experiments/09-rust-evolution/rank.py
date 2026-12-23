"""Apply the predeclared target to the saved paired rounds and build records."""
import csv
from statistics import median
import sys

from compile_grid import ALL, DATA, MATRIX, VARIANTS, bench


def read(stem):
    with (DATA/(stem+'.csv')).open() as f:
        return list(csv.DictReader(f))


def rank(stage):
    builds = read(stage+'-build')
    checks = {r['label']:r['sha'] for r in read(stage+'-checks')}
    scores = {r['label']:r for r in read(stage+'-mix') if r['caller']==r['reports']=='all'}
    rows = []
    for label in MATRIX+[ALL]:
        costs = []
        for mode in ['clean','cached','edit']:
            rs = [r for r in builds if r['label']==label and r['mode']==mode]
            assert len(rs)==5 and all(int(r['rustc_calls'])==(0 if mode=='cached' else 2) for r in rs)
            if mode=='clean' and label!=ALL:
                assert rs[0]['exe_sha']==checks[label]
            costs += [median(int(r[f]) for r in rs) for f in ['wall_ns','cpu_ns','rss_kib']]
        score = scores.get(label)
        fields = [float(score[x]) for x in ['total','ratio','hi']] if score else ['']*3
        rows.append([label,*costs,*fields,bool(score and fields[-1]<=1.05)])
    bench.run.save(stage+'-rank','label clean cpu rss cached cached_cpu cached_rss edit edit_cpu edit_rss ns ratio hi qualifies',rows)
    for v in VARIANTS+['all']:
        eligible = [r for r in rows if (v=='all' or r[0].startswith(v)) and r[-1]]
        for i in (1,7):
            best = min(eligible,key=lambda r:r[i],default=None)
            print(v,'clean' if i==1 else 'edit',best and (best[0],best[i]/1e6))


if __name__=='__main__':
    rank(sys.argv[1])
