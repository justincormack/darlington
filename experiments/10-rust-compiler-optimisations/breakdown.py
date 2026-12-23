"""Phase and stream comparisons on the frozen inputs, including each caller."""
from collections import defaultdict
from statistics import mean
from matrix import bench
from review import read


def breakdown():
    rows=[]
    for stage in ['fresh','fresh-layout','ordinary-layout']:
        data=defaultdict(list)
        for r in read(stage):
            if int(r['round'])<5:
                continue
            v,p=r['label'].split('-',1)
            for field in ['update','query','total']:
                value=int(r[field])/int(r['reps'])
                for group in ['all',r['caller'],r['mode'],'external' if r['mode']!='scan' else
                              ('one' if r['stride']=='1' else 'other')]:
                    data[p,group,field,v,int(r['round'])].append(value)
        def series(p,group,field,v):
            return [mean(data[p,group,field,v,i]) for i in range(5,14)]
        for p,g,x,v in sorted({k[:4] for k in data}):
            if v=='base':
                continue
            for ref in ['base']+(['equal'] if stage=='fresh' and v=='joined' else []):
                a,b=[series(p,g,x,label) for label in [v,ref]]
                rows.append([stage,p,g,x,v,ref,*[round(r,4) for r in bench.run.ratio(a,b)]])
    bench.run.save('breakdown','stage profile group phase source control ratio lo hi',rows)


if __name__=='__main__':
    breakdown()
