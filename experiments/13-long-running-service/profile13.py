from run13 import *

def instrument(name,base):
    raw=W/(name+'-raw')
    raw.mkdir(exist_ok=True)
    assert not list(raw.glob('*.profraw'))
    build(name+'-gen',W/('src' if base=='A' else 'src-'+base),'-Cprofile-generate='+str(raw))

def train(name,base,mode,rate,seconds,seed,defer=False):
    raw=W/(name+'-raw')
    raw.mkdir(exist_ok=True)
    assert not list(raw.glob('*.profraw'))
    gen={'Y':'B','Z':'P'}.get(name,name)+'-gen'
    env=dict(ENV,LLVM_PROFILE_FILE=str(raw/'%m.profraw'))
    r=trial(gen,rate,seconds,seed,mode,4,env=env)
    llvm=Path(cmd('rustc','--print','sysroot'))/'lib'/'rustlib'/TARGET/'bin/llvm-profdata'
    files=sorted(raw.glob('*.profraw'))
    assert files
    merged=W/(name+'.profdata')
    cmd(llvm,'merge','-o',merged,*files)
    counts=cmd(llvm,'show','--all-functions','--counts',merged)
    (W/(name+'.counts')).write_text(counts)
    samples=[line[:280] for line in counts.splitlines() if 'worker' in line.lower()][:6]
    assert samples
    save('train-'+name,dict(run=r,instrument=sha(W/gen),raw=[sha(f) for f in files],
                           profile=sha(merged),summary=counts.splitlines()[-6:],paths=samples))
    if not defer:
        use(name,base)

def use(name,base):
    merged=W/(name+'.profdata')
    assert load('train-'+name)['profile']==sha(merged)
    build(name,W/('src' if base=='A' else 'src-'+base),'-Cprofile-use='+str(merged),sha(merged))

if __name__=='__main__':
    what,name,base,*params=sys.argv[1:]
    if what=='gen':instrument(name,base)
    elif what=='use':use(name,base)
    elif what in ('train','collect'):
        train(name,base,params[0],*map(int,params[1:]),defer=what=='collect')
