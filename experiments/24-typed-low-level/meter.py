"""Instrument at the caller boundary. Link against the same objects as the timed build."""
import re

WRAP=['-Wl,--wrap=lean_copy_expand_array_nonlinear','-Wl,--wrap=lean_array_push']
FIELDS='live capacity detaches copied growth moved pushes mismatch'.split()

def driver(src,task):
    def hook(m):
        a=m[1]
        if task=='compact':a=f'lean_ctor_get(lean_ctor_get({a},0),0)'
        if task=='old':a=f'lean_ctor_get({a},0)'
        return 'start_meter();\n'+m[0]+f'\nend_meter({a});'
    c,n=re.subn(r'(\w+) = l_target(?:___redArg)?\([^;]*;',hook,src)
    if n!=1:raise ValueError('expected one non-inline target call')
    return 'extern void start_meter(void); extern void end_meter(void *);\n'+c

def counters(text):
    return [dict(zip(FIELDS,map(int,l.split()),strict=True)) for l in text.splitlines()]

def flags(task,diag,lengths):
    issues=[]
    for i,(r,n) in enumerate(zip(diag,lengths,strict=True)):
        if r['mismatch']:issues.append((i,'unmodelled push',r['mismatch'],0))
        used,limit,unit=(r['capacity'],3*r['live']+32,'capacity') if task=='runs' else (r['copied'],n,'copied')
        if used>limit:issues.append((i,unit,used,limit))
    return issues
