"""Offline replay. Never modifies archived builds or launches agents."""
from cohorts import *
from layout import trial
def source(label):
    rep=label[1]
    if label.startswith('D'):return SRC/f'C{rep}even.{ext[rep]}'
    if label.endswith(('alloc','ablate','retry','expand')):
        n=label[:2]
        suffix=ext[rep]
        edit='stress' if label.endswith('retry') else 'base'
        if label.endswith('expand'):edit=label[2:-6] or 'base'
        text=(SRC/f'{n}{edit}.{suffix}').read_text()
        if label.endswith('expand'):text=text.replace('__attribute__((noinline))','inline __attribute__((always_inline))')
        dst=W/f'{label}.{suffix}'
        dst.write_text(text)
        return dst
    return SRC/f'{label}.{ext[rep]}'
def check_builds():
    PIPES['X']=PIPES['R'].replace('instcombine','instcombine<max-iterations=3>')
    good=bad=0
    for folder in ['build','replicas']:
        for f in sorted((D/folder).glob('*.json.gz')):
            label=f.name.split('.')[0]
            r=cli.read(f)
            src=source(label)
            assert hashfile(src)==r['source'],label
            new=build(src,r['modes'],record=False)
            assert new['input']['sha']==r['input']['sha']
            for k,c in r['cases'].items():
                v=new['cases'][k]
                if 'post' in c:assert c['post']['sha']==v['post']['sha']
                if 'failure' in c:
                    assert 'failure' in v and c['log'][-1]['stage']==v['log'][-1]['stage']
                    bad+=1
                else:
                    assert v['object']==c['object'] and v['links']==c['links'],k
                    good+=1
    print(good,'object and placement pairs,',bad,'first failures reproduced')
    for k,q in cli.read(D/'layout-build.json.gz').items():
        tag,r=trial(k[1],k[-2:],k[2:-2])
        assert k==tag and q['pads']==r['pads']
def audit():
    import run
    pairs=set()
    for folder in ['native/primary','native/derivatives','native/maintenance','layout','replicas','diagnostic']:
        raw=cli.read(ROOT/folder/'raw.json.gz')
        for group in raw['tasks'].values():
            for k,tests in group['tests'].items():
                for pad,row in tests.items():
                    assert hashfile(BUILD/k/(pad+'.so'))==row['sha256'],k
                    pairs.add((k,pad))
        with tempfile.TemporaryDirectory() as tmp:
            run.summarize(raw,Path(tmp))
            for name in ('seeds','cells','results'):
                assert (Path(tmp)/(name+'.csv')).read_bytes()==(ROOT/folder/(name+'.csv')).read_bytes(),folder
    print(len(pairs),'timed or attempted links matched and six cohorts rescored')
if __name__=='__main__':
    assert __debug__
    if 'build' in sys.argv:check_builds()
    sys.path.insert(0,str(ROOT/'native'))
    audit()
