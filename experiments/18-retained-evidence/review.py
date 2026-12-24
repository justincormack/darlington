"""Summarise file mentions in successful commands and independently reviewed patch types."""
from score import *

def review(out):
    with (D/'decisions.csv').open() as f:
        classes={r['id']:r['strategy'] for r in csv.DictReader(f)}
    rows=[]
    assert len(classes)==32
    for x,_ in sessions():
        cmd='\n'.join(c for c,code in x['commands'] if code==0)
        k=x['id']
        rows.append(dict(id=k,task=x['task'],group=x['group'],strategy=classes[k],
            reference=int('reference.rs' in cmd),properties=int('properties.md' in cmd),
            history=int('history.md' in cmd),lean=int('.lean' in cmd),
            lake=int('lake build' in cmd),local_timing=int('Instant' in cmd),
            no_exit_status=sum(code is None for _,code in x['commands'])))
    table(out,'activity',rows)

if __name__=='__main__':review(D)
