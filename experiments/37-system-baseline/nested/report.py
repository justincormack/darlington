from pathlib import Path
from statistics import mean,median
import csv
def inputs(path):
    return [r for r in csv.DictReader(open(path)) if int(r['rep'])>=0]
def compare(measurements):
    times=[[measurements[i,str(arm)] for i in range(len(measurements)//2)] for arm in (0,1)]
    a,b=times
    print('medians ms',round(median(a)/1e6,3),round(median(b)/1e6,3),
          'paired saving %',round(100*(1-median(y/x for x,y in zip(a,b))),2),
          'ns/lookup saved',round(median(x-y for x,y in zip(a,b))/192000,2))
for h in ['51','81']:
    print(h,'isolated')
    compare({(int(r['rep']),r['arm']):int(r['ns']) for r in inputs('nested/isolated.csv') if r['history']==h})
for f in sorted(Path('data/evaluation').glob('A1cp1_*.csv')):
    points=[r for r in inputs(f) if r['class']=='point']
    for scope in ['caller','point']:
        print(f,scope)
        times={}
        for r in points:
            k=(int(r['rep']),r['arm'])
            if r['phase']=='open':times[k]=-int(r['cpu'])
            if scope=='caller' and r['phase']=='foreground':times[k]+=int(r['cpu'])
            if scope=='point' and r['phase']=='done':times[k]=int(r['cpu'])
        compare(times)
