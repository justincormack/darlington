"""Diagnostic only. Count last references at the element decrement in array_uset."""
import shlex
import subprocess as sp

from bench import BUILD, BIN, CLANG, MODES
from callers import CALLERS, JOBS
from analyse import save

sp.run(['lake','build','pipeline'],check=True)
header = (BIN.parent/'include/lean/lean.h').read_text()
site = 'lean_object ** it = lean_array_cptr(r) + i;\n    lean_dec(*it);'
assert header.count(site)==1
(BUILD/'observed.h').write_text(header.replace(site,site.replace('lean_dec(*it);',
    'writes++; last += lean_is_exclusive_obj(*it); lean_dec(*it);')))
core = BUILD/'ir/Sparse/Core.c'
source = core.read_text().replace('#include <lean/lean.h>', '''
static unsigned writes, last;
extern int printf(const char *, ...);
#include "observed.h"
__attribute__((destructor)) static void report(void) {
    printf("%u %u\\n", writes, last);
}''')
(BUILD/'observed.c').write_text(source)
args = shlex.split((BUILD/'bin/pipeline.rsp').read_text())
args[args.index(str(core)+'.o.export')] = str(BUILD/'observed.o')
sp.run([BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-c',BUILD/'observed.c',
        '-o',BUILD/'observed.o'],check=True)
sp.run([CLANG,'-o',BUILD/'observed',*args],check=True)
rows = []
for n,pattern,caller,mode in JOBS:
    line = f'{n} 1 {pattern} {CALLERS.index(caller)} {MODES.index(mode)}\n'
    result = sp.check_output([BUILD/'observed'],input=line,text=True)
    writes,last = map(int,result.splitlines()[-1].split())
    assert writes==4*(n if pattern=='dense' else n//16),result
    rows.append([n,pattern,caller,mode,writes//4,last//4])
save('releases.csv','n pattern caller mode sets last_references',rows)
