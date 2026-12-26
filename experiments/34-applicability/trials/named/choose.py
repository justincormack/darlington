"""Run in the experiment directory with PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 trials/named/choose.py."""
import json
from pathlib import Path
from time import process_time
import library

trial = Path(__file__).parent
modules = {m:json.loads(Path(f'corpus/{m}.json').read_text()) for m in ('east','west','north','south')}
sites = json.loads((trial/'initial.json').read_text())
selected = {}
for site in sites:
    m, fn, local = site.split('.')
    module = modules[m]
    def lookup(fn,local):
        return next(st[1:] for st in module[fn] if st[0]==local)
    op,*args = lookup(fn,local)
    if op=='call':
        kind, prim = lookup(fn,args[0])
        while kind=='id':
            kind, prim = lookup(fn,prim)
        assert kind=='kernel'
    else:
        prim = op
    data, profile = lookup(fn,args[-2])
    assert data=='data'
    witness = library.apply(site,prim,profile)
    inferred = bool(witness)
    if not inferred:
        arg = args[-1]
        path = []
        while True:
            path.append(f'{fn}.{arg}')
            kind,*values = lookup(fn,arg)
            if kind=='get':
                fn = values[0]
                arg = module[fn][-1][0]
            elif kind in ('id','cut','seal'):
                arg = values[0]
            else:
                break
        if kind in ('arena','stride','span'):
            witness = library.apply(site,prim,profile,path)
    useful = (prim=='pack' and profile in (0,2)) or (prim=='update' and profile==0)
    print(site, 'inferred' if inferred else 'explicit', witness, 'target' if useful else 'skip')
    if witness and useful:
        selected[site] = witness
assert len(selected)==10
with (trial/'final.json').open('x') as out:
    json.dump(selected,out,indent=2)
    out.write('\n')
print(process_time())
