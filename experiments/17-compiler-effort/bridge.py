"""If O1 misses for every source in any state, measure O2 and repeat the matched panel."""
from choose import *
from measure import sample,check
from build import run,jobs
from linked import linked
def search():
    scoring(D)
    rescue=failures(read(D/'main-target.csv'))
    print('Bridge cases',rescue,flush=True)
    if rescue:
        for rep in range(3):
            for task in jobs(rep,rescue,['middle']):run(*task)
        for app in rescue:check(app,BASIC+['middle'],'bridge')
        for app in rescue:sample(app,BASIC+['middle'],'bridge')
    profiles=decide(D)
    linked(D,profiles)
if __name__=='__main__':search()
