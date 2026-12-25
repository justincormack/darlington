"""Setup inventory and conditional payback projections. Authoring time is a scenario input."""
from score import *
import math
def reuse(out):
    rows,_=collect()
    _,effects=aggregate(rows)
    costs=[]
    for t in tasks:
        for material in ['Task.lean','Steps.lean','Claims.txt','Proofs.lean','Control.lean']:
            name=material.split('.')[0]
            seconds=[r['costs'][name] for row in rows if row['task']==t
                     for r in [observations(row['id'])[0]] if name in r['costs']]
            costs.append(dict(task=t,file=material,source_bytes=(E/t/material).stat().st_size,
                builds=len(seconds),mean_prebuild=st.mean(seconds) if seconds else None))
    table(out/'setup.csv',costs)
    scenarios=[]
    for e in effects:
        if not e['eligible']:continue
        # Include recurring incremental packet compilation even in leave-one-out scenarios.
        for setup in (60,300):
            extra=max(0,e['extra_build'])
            uses=lambda diff:math.ceil(setup/(diff-extra)) if diff>extra else None
            scenarios.append(dict(task=e['task'],start=e['start'],end=e['end'],setup_seconds=setup,
                net_seconds=e['saved']-extra,uses=uses(e['saved']),
                min_uses=uses(e['max_drop']),max_uses=uses(e['min_drop'])))
    table(out/'reuse.csv',scenarios)
if __name__=='__main__':reuse(D)
