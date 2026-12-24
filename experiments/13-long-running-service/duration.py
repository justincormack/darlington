"""Follow-up prompted by within-trial changes in steady runs."""
from record13 import *

def jobs():
    # Same inputs as the two busy, long ordinary runs. Separate blocks.
    for a in 'PB':
        yield ('duration',a,128000,90,4101,'ordinary')
    for a in 'NAPB':
        yield ('light90',a,48000,90,4104,'ordinary')

if __name__=='__main__':
    if sys.argv[1]=='freeze':
        save('freeze-duration',dict(jobs=list(jobs()),driver=sha(W/'replay'),
            servers={a:sha(W/a) for a in 'ANBP'}))
    else:
        assert load('freeze-duration')['jobs']==[list(j) for j in jobs()]
        for j in jobs():collect(*j)
