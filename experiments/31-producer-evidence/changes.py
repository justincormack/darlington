"""Fixed simultaneous renamings plus one independent scheduling exchange per assembly leaf."""
from build import *
import re
for k,rename,left,right in [
 ('H1',{'rcx':'rdx','rdx':'rcx','edx':'ecx'},'mov r8,[rdi+rdx*8]','mov r9,[rdi+rdx*8+8]'),
 ('H2',{'r8':'r10','rdx':'r11'},'mov rcx,[rdi+8]','mov r9,[rdi+16]'),
 ('H3',{'r8':'r11','r9':'rdx','rdx':'r9'},'mov rcx,[rdi]','mov rdx,[rdi+8]'),
 ('HT',{'rcx':'r10','ecx':'r10d'},'add rdi,16','add rdx,8')]:
    a=(R/'src'/(k+'.S')).read_text().splitlines()
    j=a.index(next(l for l in a if l.strip()==left))
    assert a[j+1].strip()==right
    a[j],a[j+1]=a[j+1],a[j]
    s=re.sub(r'\b\w+\b',lambda m:rename.get(m[0],m[0]),'\n'.join(a)+'\n')
    (R/'src'/(k+'v.S')).write_text(s)
