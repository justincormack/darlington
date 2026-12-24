from common12 import *
from collections import defaultdict


def score(tag,times,classes,mixes,comparisons):
    # times[arm,key] contains one time per request per round.
    summary=[]
    pairs=[]
    for (a,k),ts in times.items():
        assert len(ts)==14 and min(ts)>0
        summary.append([a,k,classes[k],*band(ts[5:])])
    save(tag+'-cases','arm case class median_ns lo hi',summary)
    arms=sorted(set(a for a,_ in times))
    for name,weights in mixes.items():
        averages={}
        for a in arms:
            def cost(r):
                return sum(w*mean(times[a,k][r] for k,c in classes.items() if c==i)
                           for i,w in enumerate(weights))/sum(weights)
            averages[a]=[cost(r) for r in range(5,14)]
        for x,y in comparisons:
            ratios=[a/b for a,b in zip(averages[x],averages[y])]
            indiv=[median(a/b for a,b in zip(times[x,k][5:],times[y,k][5:])) for k in classes]
            pairs.append([name,x,y,round(median(averages[x])),round(median(averages[y])),
                          *band(ratios),sum(v<.95 for v in indiv),sum(v>1.05 for v in indiv),round(max(indiv),4)])
        for w,x,y,z in ('ABCD','AYCZ','RSTU'):
            if {w,x,y,z}<=set(arms):
                q=[(d/c)/(b/a) for a,b,c,d in zip(averages[w],averages[x],averages[y],averages[z])]
                pairs.append([name,z+'/'+y,x+'/'+w,'-','-',*band(q),'-','-','-'])
    save(tag+'-score','mix x y x_ns y_ns ratio lo hi wins losses worst',pairs)


FACTOR=['BA','DC','CA','DB','DA']
