from common import *
def variant(name,patches):
    root=W/'base'
    pp=[E/'patches'/(p+'.patch') for p in patches]
    if pp:run('git','apply',*pp,cwd=root)
    try:
        for args in [['build','--release','--bin','rg'],['test','--workspace','--exclude','grep-pcre2','--lib','--tests']]:
            t=time.monotonic()
            out=run('cargo',*args,'-j8','--offline','--locked',cwd=root,stderr=sp.STDOUT)
            print(name,args[0],time.monotonic()-t,flush=True)
            if args[0]=='build':shutil.copy2(root/'target/release/rg',W/name)
            else:dump(D/f'test-{name}.json',dict(sha=sha(W/name),tests=[s for s in out.decode().splitlines() if s.startswith('test result:')]))
    finally:
        if pp:run('git','apply','--reverse',*pp,cwd=root)
if __name__=='__main__':
    for name in sys.argv[1:]:variant(name,[] if name=='o' else name.split('-'))
