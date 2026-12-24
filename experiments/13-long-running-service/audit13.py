"""Audit the saved evidence without a build, network access or a running service."""
import os, sys, tempfile
import order13, score13, capacity_score
from score13 import D,load,sha

def identities(local):
    work=D.parents[2]/'.lake'/'rust13'
    baseline=load('build-A')
    if local:assert sha(work/'replay')==load('freeze-steady')['driver']
    for arm,source in zip('ABNPHCYZ','AANNHCAN'):
        b=load('build-'+arm)
        for field in ['pin','lock','args']:
            assert b[field]==baseline[field]
        assert all(row['sha']==b['sha'] for row in load('fixtures-'+arm))
        assert [row['workers'] for row in load('fixtures-'+arm)]==[1,2]
        test=load('test-'+source)
        assert test['source']==b['patch'] and test['counts'][1]==0
        assert not b['profile_warnings']
        if local:assert sha(work/arm)==b['sha']
        if arm in 'BPYZ':
            t=load('train-'+arm)
            gen=t['run']['arm']
            assert b['training']==t['profile'] and t['instrument']==load('build-'+gen)['sha']
            assert load('build-'+gen)['patch']==b['patch'] and t['paths']
            if local:
                assert sha(work/gen)==t['instrument']
                assert sha(work/(arm+'.profdata'))==t['profile']
                assert [sha(p) for p in sorted((work/(arm+'-raw')).glob('*.profraw'))]==t['raw']
    assert len({load('train-'+a)['profile'] for a in 'BPYZ'})==4

def tables():
    measured=0
    with tempfile.TemporaryDirectory() as tmp:
        out=score13.Path(tmp)
        real=D
        for f in real.iterdir():
            if not f.name.endswith('.csv'):os.symlink(f,out/f.name)
        score13.D=order13.D=out
        for group in ['steady','history','long','duration','refresh']:
            m=load('freeze-'+group)
            for f,h in m.get('scripts',{}).items():
                assert sha(real.parent/f)==h,f
            if 'config' in m:assert sha(real.parent/'service.toml')==m['config']
            assert all(load('build-'+a)['sha']==h for a,h in m['servers'].items())
            assert len({(j[0],j[1],j[4],j[5]) for j in m['jobs']})==len(m['jobs'])
            score13.statistics(group)
            measured+=sum(j[2]*j[3] for j in m['jobs'])
        order13.order()
        capacity_score.capacity()
        repeats=[]
        for tag,a,seed,mode in [('history','N',2009,'shift'),('long','A',4101,'ordinary')]:
            r,_,_=score13.trial('repeat',a,seed,mode)
            first,_,_=score13.trial(tag,a,seed,mode)
            for k in ['arm','mode','sha','driver','rate','workers','clients','secs','seed']:
                assert first[k]==r[k]
            for d,record in [(tag,first),('repeat',r)]:
                repeats.append([d,a,seed,*[round(float(x),3) for x in score13.summary(record)]])
        score13.save('repeat-score','tag arm seed '+' '.join(score13.FIELDS),repeats)
        for csv in out.glob('*.csv'):
            assert csv.read_bytes()==(real/csv.name).read_bytes(),csv
    print(f'All manifests and regenerated tables agree. {measured:,} scored requests.')

if __name__=='__main__':
    identities('--local' in sys.argv)
    tables()
