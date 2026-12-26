"""Isolate the seeded ABI failure from the even-predicate obligation."""
from analyse27 import *

def controls():
    rows=[]
    for arm in 'ST':
        k='compact-'+arm+'R1'
        r=result(k)
        i=nominations()[k]['picks']['live84']
        original=(ROOT/'compact/matched.s').read_text()
        versions=[('old predicate',original),('broken starter',r['starter'])]
        if i is not None:versions.append(('delivered',r['attempts'][i]['src']))
        token=None
        for name,src in versions:
            with tempfile.TemporaryDirectory() as temp:
                d=Path(temp)
                f=packet(d,*r['job'])
                f.write_text(src)
                obj=build(d,arm)
                meta=d/'interface.json'
                check=check27.check(d/'kernel.o',meta)
                prior=check27.check(d/'kernel.o',meta,token) if token else None
                token=token or check['binding']
                try:
                    validate(d,102)
                    gate='passed'
                except ValueError as e:gate=str(e).strip()
                rows.append(dict(arm=arm,name=name,check=check,old_token=prior,gate=gate,obj=obj))
    write(DATA/'repair.json',rows)
if __name__=='__main__':controls()
