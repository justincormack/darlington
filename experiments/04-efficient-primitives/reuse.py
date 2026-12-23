"""Retest the decision against checked direct access, keeping fresh samples."""
from measure import P, save, output, median, defaultdict, sys, HERE
sys.path.insert(0,str(HERE.parent/'02-property-driven-updates'))
from analyse import interval

raw,summary = [],[]
for repeat in range(3):
    runs = defaultdict(list)
    lines = output(P/'rowsO3').splitlines()
    for line in lines:
        r,n,l,p,u,pad,mod,hits,batches,build,loop,total,h = line.split(',')
        if n!='32771' or (l,p) not in [('pad','known'),('lean','checked'),('lean','general')]:
            continue
        raw.append([repeat,r,l,p,u,hits,batches,total,h])
        runs[p,u].append(int(total)/int(batches))
    for uses in ('1','8'):
        for a,b in [('known','checked'),('checked','general')]:
            x,y = runs[a,uses],runs[b,uses]
            assert len(x)==len(y)==14
            summary.append([repeat,uses,a,b,median(x[5:]),median(y[5:]),*interval(x[5:],y[5:])])
save('reuse','run round layout path uses hits batches total checksum',raw)
save('reuse-summary','run uses a b ns_a ns_b ratio lo hi effect',summary)
