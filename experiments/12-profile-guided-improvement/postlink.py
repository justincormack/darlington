"""Profile a specific final ELF with perf, then reorder it using Debian BOLT."""
from common12 import *

TOOLS=WORK/'bolt/usr/lib/llvm-19/bin'


def bolt(parent,out,workload):
    d=out.parent
    elf=run(['readelf','-SW',parent])
    assert '.symtab' in elf and '.rela.text' in elf
    data=d/'perf.data'
    fdata=d/'perf.fdata'
    cmd=['perf','record','--no-buildid-cache','-e','cycles:u','-j','any,u','-c','200003',
         '-o',data,'--',*workload]
    convert=[TOOLS/'perf2bolt','-p',data,'-o',fdata,parent]
    reorder=[TOOLS/'llvm-bolt',parent,'-o',out,'-data='+str(fdata),'-reorder-blocks=ext-tsp',
             '-reorder-functions=hfsort','-split-functions','-split-all-cold','-split-eh','-dyno-stats']
    logs=[]
    for args in [cmd,convert,reorder]:
        p=sp.run(args,cwd=HERE,env=ENV,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,errors='replace')
        logs.append(clean('$ '+' '.join(map(str,args))+'\n'+p.stdout))
        (d/'bolt.log').write_text('\n'.join(logs))
        if p.returncode:
            raise RuntimeError(p.stdout[-1500:])
    lines=[l.rstrip() for log in logs for l in log.splitlines()
           if re.search(r'^\$|sample|coverage|mismat|stale|processed|profile|split|branches|instructions|BOLT-WARNING',l,re.I)]
    return dict(parent_sha=sha(parent),perf=sha(data),fdata=sha(fdata),records=len(fdata.read_bytes().splitlines()),
                evidence=lines[:45]+(lines[-8:] if len(lines)>45 else []))
