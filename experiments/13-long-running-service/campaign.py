"""Shuffled paired schedules with shared ordinary controls for the history comparison."""
from record13 import *

def jobs(group):
    if group=='steady':
        for n in range(1,10):
            rng=random.Random(190+n)
            for rate in rng.sample([48000,128000],2):
                for a in rng.sample('ABNP',4):
                    yield ('low' if rate==48000 else 'busy',a,rate,9,1000+n,'ordinary')
    if group=='history':
        for n in range(1,10):
            rng=random.Random(290+n)
            for m in rng.sample(['ordinary','shift','even'],3):
                for a in rng.sample('ABNP',4):
                    yield ('history',a,128000,9,2000+n,m)
    if group=='long':
        for i,mode in enumerate(('ordinary','shift')):
            for a in ['AN','NA'][i]:
                yield ('long',a,128000,90,4101+i,mode)
        for a in 'AN':
            yield ('multi',a,128000,9,4103,'shift',2)
    if group=='refresh':
        for n in range(1,10):
            for a in random.Random(390+n).sample('BPYZ',4):
                yield ('refresh',a,128000,9,3000+n,'shift')

def manifest(group):
    runs=list(jobs(group))
    labels=sorted({args[1] for args in runs})
    config=dict(jobs=runs,config=sha(E/'service.toml'),driver=sha(W/'replay'),
                servers={a:sha(W/a) for a in labels},
                scripts={f:sha(E/f) for f in ['replay.rs','record13.py','run13.py','campaign.py']})
    for a in labels:
        assert load('fixtures-'+a)[0]['sha']==config['servers'][a]
        assert load('build-'+a)['sha']==config['servers'][a]
    return json.loads(json.dumps(config))

if __name__=='__main__':
    for group in sys.argv[2:]:
        m=manifest(group)
        if sys.argv[1]=='freeze':
            save('freeze-'+group,m)
        else:
            assert sys.argv[1]=='run' and load('freeze-'+group)==m
            for args in m['jobs']:collect(*args)
