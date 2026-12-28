from pathlib import Path
import csv,json
from collections import defaultdict
out=Path('results')
def elapsed(d,prefix=''):
    start,end=(float((d/(prefix+s)).read_text().strip().splitlines()[0]) for s in ['start','end'])
    assert 0<end-start<1000
    return start,end,end-start

def sessions():
    for a in 'ABCD':
        w=Path('workers')/a
        for name in ('base','port','dual','single','shift','active','tune','final','control','repeat','repeat1','prior'):
            if name=='port': yield a,name,*elapsed(w/'base','port.')
            elif (w/name/'end').is_file(): yield a,name,*elapsed(w/name)
    for s in 'repair fresh transfer'.split():
        if (Path(s)/'end').is_file(): yield '-',s,*elapsed(Path(s))
    for a in 'RM':
        for i in range(5):
            d=Path('transfer')/a/str(i)
            if (d/'end').is_file(): yield a,str(i),*elapsed(d)

if __name__=='__main__':
    costs=defaultdict(dict)
    with (out/'sessions.tsv').open('w') as f:
        wr=csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('arm task start end seconds'.split())
        for a,t,s,e,d in sessions():
            wr.writerow([a,t,s,e,round(d,3)])
            costs[a][t]=d
    for a,v in costs.items():
        print(a,{k:round(u,2) for k,u in v.items()})
        for both,one in [('dual','single'),('final','control'),('repeat','repeat1')]:
            if both in v and one in v: print(both,round(v[both]-v[one],2),round(100*(v[both]/v[one]-1),2))
        print('history',round(sum(v.get(k,0) for k in 'base port dual shift active tune final'.split()),2))
    print('agent total',sum(sum(v.values()) for v in costs.values()))
