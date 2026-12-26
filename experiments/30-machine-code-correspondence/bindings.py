"""Archive check. Verify digests and byte/claim identities, including stale controls."""
from evaluate import *
import functools
reg=read(D/'registration.json')
roles=read(ROOT/'roles/roles.json')
refs=read(ROOT/'roles/review.json.gz')['records']
tables=read(D/'tables.json.gz')['bindings']
case=read(ROOT/'cases/manifest.json')
faults={r['name']+'.0':r for r in records(ROOT/'faults/manifest.csv')}

def positions(r, key):
    if r['status']!='ok':return False
    h=roles[key]
    return all(r.get(w)==h[w] for w in ['header','table','back']) and r.get('k')==refs[key]['k']

def verify_case(key):
    h=roles[key]
    name,pad=key.split('.')
    b=reg['hashes'][key][0]
    assert b==case[name]['placements'][pad]['binary']==refs[key]['binary']==tables[key]['binary']==h['binary']
    assert reg['hashes'][key][1]==h['sidecar']
    assert h['table']==tables[key]['table'] and refs[key]['table_sha256']==tables[key]['data'][1:]
    assert refs[key]['instructions'][0][0]==h['header']
    assert refs[key]['instructions'][-1][0]==h['back']
    if case[name].get('nominations'):assert b==case[name]['prior'][pad]
    return digest([roles[key],refs[key],tables[key],case[name]])

def current(rec,version,b,h):
    return rec['binding']==digest([version,dict(binary=b,hint=h),rec['result']])

def audit_delivery(j,s):
    job=read(archive(j,s))
    src=job['watched'].get('checker.py','')
    version=sha(src)
    assert len(src.encode())<=70000 and not set(job['changed'])-{'checker.py'}
    assert job['thread'] and job['status'] in (0,-9)
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        packet(d,j,s)
        for f in d.iterdir():
            assert sha(f.read_bytes())==job['initial'][f.name],(j,s,f.name)
    a=read(path(j,s,False))
    before=read(path(j,s,True)) if s<3 else {}
    differences=[]
    for m,q in a.items():
        assert q['version']==version
        for key,b,h in cases(m,q['rows']):
            row=q['rows'][key]
            assert current(row,version,sha(b),digest(h))
            assert row['binary']==sha(b) and row['hint']==digest(h)
            if key in roles:
                alternate=key.split('.')[0]+('.0' if key.endswith('.32') else '.32')
                assert not current(row,version,roles[alternate]['binary'],digest(h))
            assert not current(row,version+'x',sha(b),digest(h))
            assert not current(row,version,sha(b),digest([h]))
            r=row['result']
            if m in before and key in before[m]['rows']:
                early=before[m]['rows'][key]
                assert early['result']['status']==r['status'],(j,s,m,key)
                if early['binding']!=row['binding']:differences.append((m,key))
    return dict(key=job['key'],thread=job['thread'],version=version,
                prior_serialization_changes=differences,receipts=digest(a))
def run_checks():
    assert reg['initial']=={f:sha((ROOT/f).read_bytes()) for f in reg['initial']}
    assert len(roles)==len(refs)==len(tables)==len(reg['hashes'])==68
    maps={key:verify_case(key) for key in roles}
    jobs_checked=[audit_delivery(j,s) for j in jobs for s in range(4)]
    assert len({r['thread'] for r in jobs_checked})==len(jobs_checked)
    print('bindings',len(maps),'versions',len(jobs_checked),'early variations',
          sum(len(r['prior_serialization_changes']) for r in jobs_checked))
    return dict(cases=maps,runs=jobs_checked,sources={
        f:sha((ROOT/f).read_bytes()) for f in ['roles/review.py','roles/roles.json','kit.py',
        'batch.py','evaluate.py','study.py','tables.py','Iteration.lean','data/tables.json.gz']})

if __name__=='__main__':
    t=time.monotonic()
    checks=run_checks()
    print('audit seconds',time.monotonic()-t)
    f=D/'bindings.json'
    if 'write' in sys.argv:write(f,checks)
    assert checks==read(f)
