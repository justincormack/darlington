"""Post hoc copy-path diagnostic in disposable native builds, outside timed executables."""
from lineage import *
import concurrent.futures
instrument="""
extern int dprintf(int, const char *, ...);
static size_t writes, shared, slots, creates;
__attribute__((destructor)) static void report_counts(void) {
    dprintf(2, "%zu %zu %zu %zu\\n", creates, writes, shared, slots);
}
static lean_object *track_write(lean_object *a, lean_object *i, lean_object *v) {
    ++writes;
    if (!lean_is_exclusive(a)) { ++shared; slots += lean_array_size(a); }
    return lean_array_fset(a,i,v);
}
static lean_object *track_create(lean_object *n, lean_object *v) {
    ++creates;
    return lean_mk_array(n,v);
}
"""
def probe(job):
    key,stage,b=job
    src=W/'native'/key
    for f in ['Solution.c','Spec.c','Main.c','bench']:assert sha((src/f).read_bytes())==b['files'][f]
    c=(src/'Solution.c').read_text()
    assert not re.search(r'= lean_array_(?:u)?set\(',c)
    assert '= lean_array_fset(' in c and '= lean_mk_array(' in c,key
    c=c.replace('= lean_array_fset(','= track_write(').replace('= lean_mk_array(','= track_create(')
    c=c.replace('#include <lean/lean.h>','#include <lean/lean.h>\n'+instrument)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'Probe.c').write_text(c)
        p=execin(d,['leanc','-O3',str(src/'Spec.c'),'Probe.c',str(src/'Main.c'),'-o','probe'])
        assert not p.returncode,(key,p.stdout[:500])
        r=sp.run([str(d/'probe'),'7822','512','128'],capture_output=True,text=True,timeout=12,check=True)
        vals=list(map(int,r.stderr.split()))
        sums=[int(l.split()[1]) for l in r.stdout.splitlines()]
    assert sums==expected[stage],key
    text=int(sp.check_output(['size',src/'bench'],text=True).splitlines()[1].split()[0])
    return dict(draft=key,text=text,**dict(zip(['create','writes','copies','slots'],vals,strict=True)))
def jobs(ks):
    for s in stages:
        if s!='both':yield s,s,load(D/'controls'/(s+'.json'))
    for k in ks:
        n=len(grades(k))
        if n not in gates(k,None,load(D/'review.json')['excluded'])[0]:continue
        yield k+'-'+str(n),k[2:],load(runpath(k)/f'build{n}.json')
if __name__=='__main__':
    ks=sys.argv[1:] or [k for s in stages for k in sorted(labels(s))]
    expected={s:oracle(s,7822,512,128) for s in stages}
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        table(D/'allocation.csv',list(pool.map(probe,jobs(ks))))
