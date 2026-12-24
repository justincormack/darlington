"""Sensitivity only. Relink the two distinct sources at the three fixed checkpoints."""
from runtime import *
from ledger import table
def address(exe):
    names=run('nm','-n',exe).decode().splitlines()
    return next(int(s.split()[0],16) for s in names if s.endswith('GitignoreBuilder5build'))
def inspect(i):
    meta={}
    for a in 'AB':
        exe=binary(i,a)
        meta[a]=dict(sha=sha(exe),addr=address(exe),base=a)
        source(i,a,W/'clean')
        for pad in [4,52]:
            name=a+str(pad)
            dest=binary(i,name)
            opt='link-arg=-Wl,--build-id=0x'+'14'*pad
            run('cargo','rustc','--release','--bin','rg','--locked','--offline','-j8',
                '--target-dir',W/'empty','--','-C',opt,cwd=W/'clean')
            shutil.copy2(W/'empty/release/rg',dest)
            meta[name]=dict(sha=sha(dest),addr=address(dest),base=a,option=opt)
    dump(D/f'links-{i:02}.json',meta)
def measure(i):
    arms={a:binary(i,a) for a in ['A','B','A4','B4','A52','B52']}
    trial(i,'placement',arms)
def summarize_layout(folder):
    rows=[]
    for i in [0,25,50]:
        meta=load(D/f'links-{i:02}.json')
        r=load(D/'placement'/f'{i:02}.json')
        assert all(v['sha']==r['sha'][a] and r['truth'][a]==r['truth']['A'] for a,v in meta.items())
        for suffix in ['','4','52']:
            a,b='A'+suffix,'B'+suffix
            ratios=sorted(sum(x['times'][b])/sum(x['times'][a]) for x in r['rounds'])
            rows.append([i,suffix or 'default',meta[a]['addr']%64,meta[b]['addr']%64,
                         *[round(ratios[j],5) for j in [1,4,7]]])
    table(folder,'placement','step note A_mod64 B_mod64 second median eighth',rows)
if __name__=='__main__':
    for i in [0,25,50]:inspect(i)
    for i in [0,25,50]:measure(i)
    summarize_layout(D)
