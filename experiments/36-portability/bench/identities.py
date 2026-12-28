"""Check recorded inputs, regenerated links and timing keys without overwriting data."""
from trial import *
from collections import Counter
import csv,tempfile
if not __debug__: raise RuntimeError("Assertions required")
Path("build").mkdir(exist_ok=True)
out=Path('results')
with tempfile.TemporaryDirectory(dir='build') as d:
    for g in ('early','late','fresh','transfer'):
        records=list(map(json.loads,(out/(g+'.jsonl')).read_text().splitlines()))
        native={}
        for r in records:
            arch,tag=r['arch'],r['tag']
            new=build(arch,list(map(Path,r['files'])),Path(d)/g/tag)
            for k in ('sources','objects'):
                assert new[k]==r[k],(g,arch,tag,k)
            for pad,l,saved in zip([0,32],new['links'],r['links'],strict=True):
                assert l['hash']==saved['hash'] and l['symbols']==saved['symbols'],(g,arch,tag,pad)
                if arch=='x86_64': native[tag,pad]=l['hash']
        print(g,2*len(records),'links reproduced',flush=True)
        for table in {'late':['late','repeatLate','quiet'],'fresh':[]}.get(g,[g]):
            got=Counter()
            with (out/(table+'.csv')).open() as f:
                for row in csv.DictReader(f):
                    t,p=row['tag'],int(row['pad'])
                    assert native[('ref' if t=='dup' else t),p]==row['hash']
                    got[t,p,int(row['seed'])]+=1
            expected=Counter((t,p,s) for t,p in [*native,('dup',0),('dup',32)]
                             for s in range(360701,360710))
            assert got==expected,table
            print(table,len(got),'paired observations bound',flush=True)
