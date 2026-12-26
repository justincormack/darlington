"""Derive source changes and measure cohorts separately against fixed anchors."""
from build import *
controls='Bscalar Bvector Cscalar Casm Tscalar TMbaseR3 TMcarryR3'.split()
names=[a+b for a in 'BCT' for b in 'HEI']
edits='helper name aggregate order param constant stress'.split()
def manifest(tag,keys):
    rows=[dict(key=k,task=k[0],ref=k[0]+'HbaseRust') for k in keys]
    assert len(set(keys))==len(keys)
    assert all((BUILD/k/'32.so').exists() for k in keys)
    assert all(r['ref'] in keys for r in rows)
    cli.write(D/(tag+'.json'),rows)
    cli.write(W/(tag+'.json'),rows)
def keys(q):return [k for k,c in q['cases'].items() if 'links' in c]
def primary_keys():
    return controls+[k for n in names for k in keys(cli.read(D/'build'/f'{n}base.json.gz'))]
def anchors():return [j+'HbaseRust' for j in 'BCT']
def variants():
    ready=anchors()
    for n in names:
        for edit in edits:
            src=SRC/(n+edit+'.'+ext[n[1]])
            if src.exists():ready+=keys(build(src,['R3']+(['Rust'] if n[1]=='H' else [])))
    manifest('derivatives',ready)
def retry():
    PIPES['X']=PIPES['R'].replace('instcombine','instcombine<max-iterations=3>')
    src=W/'CHretry.rs'
    shutil.copyfile(SRC/'CHstress.rs',src)
    return keys(build(src,['X3']))
def supplement():
    more=anchors()
    for n in names:
        def emit(label,change,modes):
            original=SRC/(n+'base.'+ext[n[1]])
            src=W/(n+label+original.suffix)
            src.write_text(change(original.read_text()))
            more.extend(keys(build(src,modes)))
        emit('alloc',lambda s:s,['Rb'])
        if n in ('BE','CE'):
            emit('expand',lambda s:s.replace('__attribute__((noinline))','inline __attribute__((always_inline))'),['M3','R3','F3'])
            for change in edits[:-1]:
                original=SRC/(n+change+'.c')
                if not original.exists():continue
                src=W/(n+change+'expand.c')
                src.write_text(original.read_text().replace('__attribute__((noinline))','inline __attribute__((always_inline))'))
                more.extend(keys(build(src,['R3'])))
        if n in ('BH','BE','BI','CH','CE','CI'):
            emit('ablate',lambda s:s,['N3','S3','P3'])
    for r in 'HEI':
        src=SRC/('C'+r+'even.'+ext[r])
        if src.exists():more+=keys(build(src,['R3','F3']+(['Rust'] if r=='H' else [])))
    manifest('maintenance',more+retry())
if __name__=='__main__':
    if sys.argv[1]=='base':manifest('manifest',primary_keys())
    elif sys.argv[1]=='edits':variants()
    else:supplement()
