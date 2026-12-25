"""Count copy-path entries at array writes in diagnostic builds only."""
from reserve import *
from choices import put

PROBE=r'''
extern int dprintf(int,const char *,...);
static size_t writes,shared,slots;
static lean_object *observe(lean_object *a,size_t i,lean_object *v) {
    ++writes;
    if (!lean_is_exclusive(a)) {
        ++shared;
        slots+=lean_array_size(a);
    }
    return lean_array_uset(a,i,v);
}
__attribute__((destructor)) static void report(void) {
    dprintf(2,"%zu %zu %zu\n",writes,shared,slots);
}
'''


def probe(k,i,expected):
    d=path_for(k,i)
    c=(d/'Solution.c').read_text()
    assert digest(c)==metadata(k)[str(i)]['c']
    c,count=re.subn('= lean_array_uset\\(', '= observe(',c)
    assert count>0
    inc='#include <lean/lean.h>'
    assert inc in c
    c=c.replace(inc,inc+PROBE)
    with TemporaryDirectory(dir=d) as tmp:
        sub=Path(tmp)
        for f in ['Spec.olean','Solution.olean']:shutil.copyfile(d/f,sub/f)
        (sub/'Solution.c').write_text(c)
        (sub/'Main.lean').write_text(harness('compact','diagnostic'))
        run(sub,['lean','-j1','-c','Main.c','Main.lean'])
        run(sub,['leanc','-O3',str(OUT/'inputs/compact/Spec.o'),'Solution.c','Main.c','-o','probe'])
        p=run(sub,['./probe',str(RESERVE[0])])[0]
        assert [int(l.split()[1]) for l in p.stdout.splitlines()]==expected
        writes,shared,slots=map(int,p.stderr.split())
        assert 0<shared<=writes
        return dict(id=k,i=i,name=read(k)['attempts'][i-1]['name'],sites=count,
                    writes=writes,shared=shared,slots=slots,probe=digest(c))


if __name__=='__main__':
    LENGTHS['diagnostic']=(509,381,1280)
    expected=sums('compact','diagnostic')[str(RESERVE[0])]
    put('copies',[probe(k,i,expected) for k,i in
                  [('1Ccompact',41),('1Ccompact',44),('1Dcompact',9)]],'--check' in sys.argv)
