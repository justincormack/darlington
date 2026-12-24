"""Capacity probes after the latency comparison. Keep even censored runs."""
from run13 import *
import random

if __name__=='__main__':
    rng=random.Random(1309)
    for mix,rates in [('ordinary',[160000,192000,224000,256000]),('large',[128000,160000,192000])]:
        for rate in rates:
            for a in rng.sample('ANPB',4):
                name=f'capacity-{mix}-{rate}-{a}'
                if (D/(name+'.json')).exists():continue
                try:
                    r=trial(a,rate,3,501,mix,4)
                    r['sha']=sha(W/a)
                except AssertionError as ex:
                    if 'timeout lane' not in str(ex):raise
                    r=dict(arm=a,sha=sha(W/a),rate=rate,mode=mix,seed=501,timeout=str(ex))
                save(name,r)
