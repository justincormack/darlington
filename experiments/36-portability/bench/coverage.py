"""Check record linkage and summarise costs and assurance."""
from trial import *
import csv
out=Path('results')
with (out/'coverage.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow('group version arch leaf_B added_B API_B generation_s link_s build_CPU_s oracle_s frozen_paths v2_paths frozen_s v2_s'.split())
    for g in sys.argv[1:]:
        rows=list(map(json.loads,(out/(g+'.jsonl')).read_text().splitlines()))
        v2={r['hash']:r for r in map(json.loads,(out/(g+'.replay')).read_text().splitlines())}
        for r in rows:
            tag=r['tag']
            assert r['sources']==[sha(Path(p)) for p in r['files']]
            old,new=[],[]
            test=0
            for pad,l in zip((0,32),r['links']):
                assert l['hash']==sha(Path('build')/g/tag/r['arch']/f'bench{pad}')
                old.append(l['proof'])
                new.append(v2[l['hash']])
                assert old[-1]['leaf']==new[-1]['leaf']
                assert l['oracle'].startswith('PASS ')
                test+=l['testSeconds']
            def count(items):
                a,b=[len(i.get('paths',[])) for i in items]
                assert a==b,(g,tag,a,b)
                return a
            syms=r['links'][0]['symbols']
            add=sum(syms[n][1] for n in ('fold','publish','seed') if n in syms)
            w.writerow([g,tag,r['arch'],syms['step'][1],add,sum(s[1] for s in syms.values()),
                        round(sum(c[1] for c in r['costs'][:-5]),4),round(sum(c[1] for c in r['costs'][-5:]),4),
                        round(sum(c[2] for c in r['costs']),4),round(test,4),count(old),count(new),
                        *[round(sum(i['seconds'] for i in items),4) for items in [old,new]]])
