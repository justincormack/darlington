"""A CPU-only lower bound on campaign outlay and explicit deployment scenarios."""
from pathlib import Path
import sys,csv,statistics
root=Path('data')

def costs(files):
    triples=[tuple(map(float,f.read_text().split()[:3])) for f in files]
    return sum(u+s for _,u,s in triples)

def ledger():
    parts={}
    for k in ['build','challenge','time']:
        parts[k]=costs(root.glob(f'evaluation/*.{k}'))
    parts['interrupted']=costs(root.glob('interrupted/*.time'))
    parts['confirmation']=costs(root.glob('confirmation/*.time'))
    parts['interference']=costs(root.glob('*/interference/*.time'))
    # Pilot and initial clean rebuild use GNU time default format.
    for f in [*root.glob('pilot*.time'),root/'clean.time']:
        u,s=f.read_text().split()[:2]
        parts[f.name]=float(u[:-4])+float(s[:-6])
    return parts

def scenarios(ident):
    parts=ledger()
    for label,v in parts.items():print(label, round(v,2))
    total=sum(parts.values())
    print('Recorded CPU seconds',round(total,2))
    data=[r for r in csv.DictReader(open(root/'confirmation/lifecycle.csv')) if r['id']==ident]
    def average(c,a):
        return statistics.mean(float(r['cpu_ms']) for r in data if r['arm']==a and r['class']==c)
    for name,counts in [('equal',[1,1,1,1]),('read',[4,4,1,1]),('churn',[1,1,8,1])]:
        x,y=(sum(n*average(c,a) for n,c in zip(counts,['point','range','churn','control'])) for a in '01')
        print(name, 'CPU ms',round(x,3),round(y,3),'saved',round(x-y,3),'fraction',round(1-y/x,4))
        if x>y:
            print('batches at recorded cost, with extra 1000 CPU s',*[round(1000*h/(x-y)) for h in (total,total+1000)])
if __name__=='__main__':
    scenarios(sys.argv[1])
