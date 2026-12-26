"""Secondary location vs register map comparison on the exposed evaluator."""
from summarize import *
import re
sys.path.insert(0,str(ROOT/'roles'))
import hints,review

def locate(f):
    start,end,asm=hints.inspect(f)
    code=[a for p,a in asm.items() if start<=p<=end]
    k=4*sum(a.startswith('vpermd ') for a in code)
    refs=set()
    for p,a in asm.items():
        m=re.match(r'lea (\w+),\[rip.*?# ([0-9a-f]+)',a)
        if not m or p>=start:continue
        for op in code:
            if re.match('v(?:pmovzxbd|movdq[au]) ymm',op) and '[' in op and m[1] in re.findall(r'\w+',op.split('[')[1]):
                refs.add(int(m[2],16))
    (addr,)=refs
    return dict(header=start,back=end,table=addr),k

def test(f,h,k,maps):
    valid=[]
    for name,m in maps.items():
        try:
            review.audit(f,dict(h,roles=m),k)
        except (AssertionError,ValueError,KeyError,TypeError,IndexError):
            continue
        valid.append(name)
    return valid

def run():
    catalog={}
    for id in sorted(originals-held_ids):
        m=roles[id+'.0']['roles']
        if m not in catalog.values():catalog[id]=m
    results=[]
    for key,ref in sorted(roles.items()):
        f=W/'links'/key
        st=time.monotonic()
        try:
            h,k=locate(f)
        except (ValueError,IndexError):
            h,k={},0
        ta=time.monotonic()
        choices=test(f,h,k,catalog)
        tb=time.monotonic()
        mapped=bool(test(f,h,k,{'actual':ref['roles']}))
        tc=time.monotonic()
        correct=all(ref[w]==h.get(w) for w in ['header','back','table']) and k==refs[key]['k']
        auto=len(choices)==1 and catalog[choices[0]]==ref['roles']
        results.append(dict(key=key,location=int(correct),matches=number(choices),
            literal=int(auto and correct),with_roles=int(mapped and correct),
            locate_s=ta-st,catalog_s=tb-ta,given_s=tc-tb))
    return results
if __name__=='__main__':
    new=run()
    f=D/'location.csv'
    if 'write' in sys.argv:table(f,new)
    old=records(f)
    for a,b in zip(new,old,strict=True):
        assert all(str(a[w])==b[w] for w in list(a)[:5])
    for w in ['location','literal','with_roles']:
        print(w,sum(r[w] for r in new),sum(r[w] for r in new if r['key'].split('.')[0] in held_ids))
    print({w:sum(float(r[w]) for r in old) for w in list(old[0])[-3:]})
