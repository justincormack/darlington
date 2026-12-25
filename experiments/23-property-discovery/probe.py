"""Instrument only generated Solution.c in a separate diagnostic build."""
import re

PRELUDE=r"""
static size_t writes, shared, copied, ctors, pushes, grows, moved;
static lean_object *track_set(lean_object *a,size_t i,lean_object *v) {
    ++writes;
    if (!lean_is_exclusive(a)) { ++shared; copied+=lean_array_size(a); }
    return lean_array_uset(a,i,v);
}
static lean_object *track_push(lean_object *a,lean_object *v) {
    ++pushes;
    if (lean_array_size(a)==lean_array_capacity(a) || !lean_is_exclusive(a)) {
        ++grows; moved+=lean_array_size(a);
    }
    return lean_array_push(a,v);
}
extern int dprintf(int,const char *,...);
void measure_result(lean_object *a,lean_object *b) {
    dprintf(2,"%zu %zu %zu %zu %zu %zu %zu %zu %zu\n",
        writes,shared,copied,ctors,pushes,grows,moved,
        lean_array_size(a)+(b?lean_array_size(b):0),
        lean_array_capacity(a)+(b?lean_array_capacity(b):0));
    writes=shared=copied=ctors=pushes=grows=moved=0;
}
"""

def instrument(c,driver,task):
    inc='#include <lean/lean.h>'
    assert inc in c and inc in driver
    c=c.replace('= lean_array_uset(', '= track_set(').replace('= lean_array_push(', '= track_push(')
    c=re.sub(r'(\w+ = lean_alloc_ctor\()',r'++ctors; \1',c).replace(inc,inc+PRELUDE)
    def add(m):
        x=m[1]
        a=f'lean_ctor_get({x},0)' if task!='runs' else x
        b=f'lean_ctor_get({x},1)' if task=='partition' else 'NULL'
        return m[0]+f'\nmeasure_result({a},{b});'
    driver,n=re.subn(r'(\w+) = l_target\([^;]*;',add,driver)
    assert n==1,n
    return c,driver.replace(inc,inc+'\nvoid measure_result(lean_object*,lean_object*);')

FIELDS='writes shared copied ctors pushes grows moved live slots'.split()
def counters(stderr):
    return [dict(zip(FIELDS,map(int,l.split()),strict=True)) for l in stderr.splitlines()]
