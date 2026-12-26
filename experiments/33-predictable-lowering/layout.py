"""Post-score diagnostic. Change only linker order of T and its live helper."""
from cohorts import *
def canonical(f):
    rows=[]
    for a,m,s in f['rows']:
        if m=='call':s='helper'
        if m.startswith('j'):s=str(int(s,0)-f['addr'])
        rows.append((a-f['addr'],m,s))
    return rows
def trial(rep,pipe,order):
    base='T'+rep+'base'+pipe
    key='T'+rep+order+pipe
    d=BUILD/key
    d.mkdir(exist_ok=True)
    shutil.copyfile(BUILD/base/'post.bc',d/'post.bc')
    log=[]
    run(d,log,'backend',llc+['-O3','-function-sections','-filetype=obj','post.bc','-o','leaf.o'])
    (d/'order').write_text('.text : { *(.text.'+('work' if order=='first' else '*diff*')+') }\n')
    pads={}
    for p in ['0','32']:
        run(d,log,'link',['ld','-shared','-z','defs','-z','noexecstack','-Bsymbolic','--build-id=none','-Ttext',hex(8192+int(p)),'--section-ordering-file=order','leaf.o','-o',p+'.so'])
        orig=inspect(BUILD/base/(p+'.so'))
        pads[p]=now=inspect(d/(p+'.so'))
        f=now['functions']
        assert len(f)==2
        for name,v in f.items():
            assert canonical(v)==canonical(orig['functions'][name])
        assert (f['work']['addr']==8192+int(p))==(order=='first')
    return key,dict(key=key,base=base,log=log,pads=pads)
if __name__=='__main__':
    results=dict(trial(r,p,o) for r in 'HEI' for p in ['R3','F3'] for o in ['first','last'])
    cli.write(D/'layout-build.json.gz',results)
    manifest('layout',['THbaseRust',*results])
