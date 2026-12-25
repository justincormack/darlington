"""Additional diagnostic. Compare elaborated terms, including changes behind identical names."""
from lineage import *
import concurrent.futures

def collect(case):
    k,n=case
    key=f'{k}-{n}'
    d=W/'native'/key
    b=load(runpath(k)/f'build{n}.json')
    for f in ['Spec.olean','Solution.olean']:assert sha((d/f).read_bytes())==b['files'][f]
    roots=[x.split()[1] for x in grades(k)[n-1]['axioms']]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Extract.lean'
        path.write_text((E/'Fingerprints.in').read_text().replace('ROOTS',','.join('`'+x for x in roots)))
        p=lean(d,str(path))
    assert not p.returncode,(key,p.stdout[:500])
    data={}
    for line in p.stdout.splitlines():
        name,(origin,(prop,(ty,(val,refs))))=json.loads(line)
        data[name]=[origin,prop,ty,val,refs]
    assert all(r in data for r in roots)
    for row in data.values():row[-1]=sorted(set(row[-1]) & data.keys())
    return key,data

def selected(ks):
    banned=load(D/'review.json')['excluded']
    for k in ks:
        good,_=gates(k,None,banned)
        if good:
            yield k,good[0]
            if good[-1]!=good[0]:yield k,good[-1]
def matching(left,right):
    shared={n for n in set(left)&right.keys() if left[n]==right[n]}
    while True:
        stable={n for n in shared if set(left[n][-1])<=shared}
        if shared==stable:return shared
        shared=stable
def comparison(out):
    terms=unpack(D/'terms.json.gz')
    rows=[]
    for key,current in terms.items():
        k,num=key.split('-')
        n=int(num)
        inv,used,nodes=bodyset(k,n)
        first=gates(k,None,load(D/'review.json')['excluded'])[0][0]
        keys=[p+'-'+str(len(grades(p))) for p in parentlist(k)]
        if n!=first:keys.append(f'{k}-{first}')
        for parent in keys:
            if parent not in terms:continue
            old=terms[parent]
            stable=matching(old,current)
            past,num0=parent.split('-')
            prev,prior,oldnodes=bodyset(past,int(num0))
            for name in sorted(prior):
                for sym in sorted(oldnodes):
                    if sym not in old or not old[sym][1] or not (sym==name or sym.endswith('.'+name)):continue
                    same=sym in current and sym in nodes
                    rows.append(dict(draft=key,parent=parent,symbol=sym,first=int(n==first),
                        final=int(n==len(grades(k))),same_source=int(name in inv and inv[name]==prev[name]),
                        used=int(same),same_type=int(same and current[sym][2]==old[sym][2]),
                        same_term=int(same and current[sym][3]==old[sym][3]),
                        same_closure=int(same and sym in stable)))
    table(out/'terms.csv',rows)
if __name__=='__main__':
    ks=sys.argv[1:] or [k for s in stages for k in sorted(labels(s))]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        terms=dict(pool.map(collect,selected(ks)))
    gz(D/'terms.json.gz',terms)
    comparison(D)
