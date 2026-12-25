"""Rerun Experiment 23's original controls without writing in its directory."""
from pathlib import Path
import sys, time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'23-property-discovery'))
import mechanism,stress,ablation
from session import WORK,write,read,table
DATA=ROOT/'data'
WORK.mkdir(exist_ok=True,parents=True)
if __name__=='__main__':
    check='--check' in sys.argv
    for m in [mechanism,ablation,stress]:
        start=time.monotonic()
        old=m.DATA
        # Only the outputs move. Sources and participant records stay in 23.
        class Redirect:
            def __truediv__(self,k):
                return (old if str(k)=='sessions.csv' else DATA)/k
        m.DATA=Redirect()
        if m is mechanism:
            if not check:m.test()
            x=read(DATA/'mechanism.json')['meta']
            for k,s in m.cases().items():
                assert x[k]['files']['Solution.lean']==m.sha(s)
                print(k,[(n,[(c['copied'],c['slots']) for c in x[k][str(n)]]) for n in (128,512,2048)])
        elif m is ablation:
            if not check:m.collect_matched()
            rows=list(m.summarise_matched())
            if not check:write(DATA/'matched.json',rows)
            assert rows==read(DATA/'matched.json')
            for k in sorted({x['key'] for x in rows}):
                vs=[x['adaptiveOverFixed'] for x in rows if x['key']==k]
                print(k,min(vs),max(vs))
        else:
            if not check:m.collect()
            m.check()
        print(m.__name__,round(time.monotonic()-start,2),flush=True)
