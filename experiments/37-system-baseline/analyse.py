"""Print report inputs. No reads of confirmation until explicitly requested."""
import csv,sys
from pathlib import Path
from statistics import median as med, mean
from score import weights

def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))
def groups(data,*keys):
    buckets={}
    for r in data:
        k=tuple(r[x] for x in keys)
        buckets.setdefault(k,[]).append(r)
    return buckets.items()
def ratio(data):
    return med([int(r['cpu']) for r in pair if r['arm']=='1'][0] /
               [int(r['cpu']) for r in pair if r['arm']=='0'][0]
               for _,pair in groups(data,'rep'))
def development():
    for (w,t),data in groups(rows('workers/development.csv'),'worker','trial'):
        d={c:ratio(values) for (c,),values in groups([r for r in data if int(r['rep'])>=0],'class')}
        print(w,t,round((1-sum(weights[k]*v for k,v in d.items()))*100,2))
def summary(phase,ident):
    folder=Path('data')/phase
    data=[r for r in rows(folder/'lifecycle.csv') if r['id']==ident]
    for (c,a),sample in groups(data,'class','arm'):
        print(c,a,*[round(mean(float(r[f]) for r in sample),4) for f in
                    ['cpu_ms','wall_ms','caller_cpu_ms','close_wall_ms','reopen_wall_ms','peak_kib','written','amplification','growth_bytes','idle_cpu_ms','idle_writes']])
    for a in ['0','1']:
        print('median recovery (ms)',a,med(int(r['wall']) for path in folder.glob(ident+'_*.csv') for r in rows(path)
                    if r['phase']=='recovered' and r['arm']==a)/1e6)
    print('text/data/bss', (folder/(ident+'.size')).read_text())
def layout():
    for path in sorted(Path('data/layout').glob('*.csv')):
        data=[r for r in rows(path) if int(r['rep'])>=0 and r['phase']=='done']
        d={c:ratio(values) for (c,),values in groups(data,'class')}
        print(path.stem,round((1-sum(weights[k]*v for k,v in d.items()))*100,2),{k:round(v,3) for k,v in d.items()})

if __name__=='__main__':
    if sys.argv[1]=='development': development()
    elif sys.argv[1]=='layout': layout()
    else: summary(*sys.argv[1:])
