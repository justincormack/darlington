"""Check final training decisions for placement reversals and sibling activity."""
from collections import defaultdict
from itertools import combinations
from statistics import geometric_mean,median
import sys

from choices import nominations,put
from evaluate import packed,label,PADS


def review(check=False):
    picks={x['id']:label(x['id'],x['selected']) for x in nominations()
           if x['point']=='300' and x['gate']=='V'}
    groups=defaultdict(list)
    for r in packed('reserve')['rounds']:
        if r['rep']==0 or r['id'] not in picks.values():continue
        quiet=not any(n for j,n in enumerate(r['sibling']) if j not in (3,4))
        ratios=[x/y for x,y in zip(r['ns'][r['id']],r['ns'][r['base']],strict=True)]
        groups[r['id'],r['pad']].append((ratios,quiet))
    scores={}
    detail=[]
    for k,candidate in sorted(picks.items()):
        def score(xs):
            return geometric_mean(median(col) for col in zip(*xs))
        all_scores=[]
        quiet_scores=[]
        for pad in PADS:
            xs=groups[candidate,pad]
            assert len(xs)==10
            quiet=[v for v,q in xs if q]
            assert quiet
            s=score([v for v,q in xs])
            qs=score(quiet)
            detail.append(dict(id=k,candidate=candidate,pad=pad,quiet=len(quiet),all=s,restricted=qs))
            all_scores.append(s)
            quiet_scores.append(qs)
        scores[k]=all_scores,quiet_scores
    flips=[]
    for k,l in combinations(sorted(picks),2):
        if k[0]!=l[0] or k[2:]!=l[2:]:continue
        ratios=[x/y for x,y in zip(scores[k][0],scores[l][0])]
        flips.append(dict(left=k,right=l,low=min(ratios),high=max(ratios),
                          reversal=int(min(ratios)<1<max(ratios))))
    put('quiet',detail,check)
    put('rank',flips,check)
    if not check:
        print(len(flips),sum(r['reversal'] for r in flips),sum(10-r['quiet'] for r in detail),
              max(abs(median(a)-median(b)) for a,b in scores.values()),
              [k for k,(a,b) in scores.items() if (max(a)<=.95)!=(max(b)<=.95)])


if __name__=='__main__':review('--check' in sys.argv)
