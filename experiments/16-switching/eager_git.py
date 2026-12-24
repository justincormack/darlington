"""Supplementary control. Prebuild from the direct edit's Git commit without a patch file."""
from account import *
def run_git():
    for rep in range(N):
        results=[]
        with tempfile.TemporaryDirectory(dir=W) as t:
            root=Path(t)/'git'
            repo(root)
            job=Path(t)/'job'
            (job/'src').mkdir(parents=True)
            (job/'src/log').write_text('MARKER\nother\n')
            original=None
            for row in choose():
                i=row['step']
                item=dict(epoch=row['epoch'],step=i,source_s=0,activate_s=0)
                if row['release']:
                    start=time.monotonic()
                    if original is None:
                        command(root,'apply','--index',str(PATCH))
                        command(root,'commit','-qm','Map immutable text directories')
                        original=command(root,'rev-parse','HEAD')
                        assert any('cherry-pick '+original in r.get('actions',[]) for r in load(D/'runs'/f'{rep}.json')['events'])
                    else:
                        command(root,'checkout','-q','-f','--detach',ORDER[i])
                        command(root,'cherry-pick','--no-commit',original)
                    item['source_s']=time.monotonic()-start
                    item.update(commit=original,tree=confirm(root,i,'M'))
                if row['release'] or row['switch']:
                    start=time.monotonic()
                    result=deploy(job,i,row['choice'])
                    item['activate_s']=time.monotonic()-start
                    assert result['accepted']
                    item['sha']=result['sha']
                results.append(item)
        dump(D/'eager'/f'{rep}.json',results)
def summarize(out):
    records=[]
    extra=sum(pricing()[i,'M'] for i in STEPS)
    for rep in range(N):
        rows=load(D/'eager'/f'{rep}.json')
        log=load(D/'runs'/f'{rep}.json')['events']
        for x,y in zip(rows,choose(),strict=True):
            assert x['epoch']==y['epoch'] and x['step']==y['step']
            if y['release']:
                assert any('cherry-pick '+x['commit'] in r.get('actions',[]) for r in log)
                assert any(r['policy']=='C' and r['epoch']==x['epoch'] and r['git_tree']==x['tree'] for r in log)
            if y['release'] or y['switch']:
                assert x['sha']==load(record(y['step'],y['choice']))['sha']
        source=sum(r['source_s'] for r in rows)
        act=sum(r['activate_s'] for r in rows)
        delays=[r['activate_s'] for r in rows if not r['source_s'] and r['activate_s']]
        assert len(delays)==9
        records.append([rep,source,act,extra,source+act+extra,sum(delays),max(delays)])
    table(out,'eager','rep source_s activate_s additional_s total_s switches_s longest_switch_s',records)
    return [st.median(c) for c in list(zip(*records))[1:]]
if __name__=='__main__':
    run_git()
    print(summarize(D))
