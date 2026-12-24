"""Freeze the selector from the pilot and the announced mix, before building the alternatives."""
from pilot import *
STEPS=[0,2,15,21,30]
RELEASES=[0,0,0,0,2,2,15,15,15,15,15,21,21,21,30,30,30,30]
PERCENT=[10,95,95,10,10,10,10,95,80,10,95,95,95,10,10,95,10,95]
def choose():
    pilot=load(D/'pilot.json')['classes']
    rows=[]
    current='R'
    for e,(step,p) in enumerate(zip(RELEASES,PERCENT,strict=True)):
        def score(a,j):
            return sum(w*pilot[k]['rounds'][j][a] for k,w in [('small',100-p),('large',p)])
        ratio=[score('map',j)/score('auto',j) for j in range(1,10)]
        med=st.median(ratio)
        if med<=.97 and sum(x<1 for x in ratio)>=7:pick='M'
        elif med>=1/.97 and sum(x>1 for x in ratio)>=7:pick='R'
        else:pick=current
        rows.append(dict(epoch=e,step=step,large=p,predicted=med,choice=pick,switch=pick!=current,
                         release=not e or step!=RELEASES[e-1]))
        current=pick
    return rows
if __name__=='__main__':
    rows=choose()
    print(''.join(x['choice'] for x in rows),sum(x['switch'] for x in rows),{x['large']:x['predicted'] for x in rows})
    dump(D/'schedule.json',rows)
