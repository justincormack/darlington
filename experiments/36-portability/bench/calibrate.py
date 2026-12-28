from trial import *
import random, statistics
os.sched_setaffinity(0,{6})
rng=random.Random(3623)
def row(p):
    return {x:int(n) for x,n in (v.split() for v in execute(p,'x86_64',3623,190).splitlines())}
for j in (0,32):
    p=Path('build/x86_64')/f'bench{j}'
    data=[]
    for i in range(9):
        pair={}
        for side in rng.sample([0,1],2): pair[side]=row(p)
        data.append([pair[0],pair[1]])
    print(j,sha(p),json.dumps(data))
    print({k:round(statistics.median(x[k]/y[k] for x,y in data),4) for k in data[0][0]})
