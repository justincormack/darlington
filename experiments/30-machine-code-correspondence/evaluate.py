"""Recreate and independently replay each anonymous validation batch."""
import json, collections
from study import *

def digest(obj):
    return sha(json.dumps(obj,sort_keys=True))
def cases(mode,keys):
    m=read(D/'registration.json')['hashes']
    for key in keys:
        parent=key
        folder='links'
        if key not in m:
            row=next(r for r in records(ROOT/'faults/manifest.csv') if r['name']+'.0'==key)
            parent=row['parent']+'.0'
            assert row['original']==m[parent][0]
            folder='faults'
        b=(W/folder/key).read_bytes()
        assert sha(b)==(row['mutant'] if folder=='faults' else m[key][0])
        h=W/'hints'/parent
        assert sha(h.read_bytes())==m[parent][1]
        hint=read(h) if mode!='blind' else None
        if mode=='short':
            hint['header']+=5
        if mode=='moved':
            hint['back']-=1
        if mode=='base':
            hint['table']+=8
        if mode=='role':
            hint['roles']={k:('input' if v=='output' else v) for k,v in hint['roles'].items()}
        yield key,b,hint
def check(src,mode,keys):
    start=time.monotonic()
    t=cpu()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'checker.py').write_text(src)
        for f in ['kit.py','batch.py']:
            shutil.copy(ROOT/f,d)
        inp=[]
        ids={}
        for key,b,h in cases(mode,keys):
            name=f'obj{len(inp):03d}'
            (d/name).write_bytes(b)
            inp.append([name,h])
            ids[key]=dict(binary=sha(b),hint=digest(h))
        (d/'inputs').write_text(json.dumps(inp))
        p=subprocess.run([sys.executable,'-B','batch.py'],env=dict(os.environ,PYTHONHASHSEED='30'),cwd=d,capture_output=True,timeout=120)
        assert p.returncode==0,p.stderr[-500:]
        rows=read(d/'out')
        version=sha(src)
        for key,rec in zip(ids,rows,strict=True):
            rec['binding']=digest([version,ids[key],rec['result']])
            ids[key].update(rec)
    return dict(version=version,wall=time.monotonic()-start,cpu=cpu()-t,rows=ids)
def replay(j,s,early):
    src=read(archive(j,s))['watched'].get('checker.py','')
    if early:
        keys=[i+'.'+pad for g in seen(j,s+1) for i in groups[g].split() for pad in ('0','32')]
    else:
        keys=sorted(read(D/'registration.json')['hashes'])
        keys+=[r['name']+'.0' for r in records(ROOT/'faults/manifest.csv')]
    results={mode:check(src,mode,keys) for mode in ('blind','hint')}
    if not early:
        for mode in ['short','moved','base','role']:
            results[mode]=check(src,mode,[i+'.0' for i in ('packed','dword','AD1','b14b0b','06d72e','MD1')])
    return results
def path(j,s,early):
    return D/('before' if early else 'audit')/f'{j}-{s}.json.gz'
def run(a):
    j,s,early,writeout=a
    out=replay(j,s,early)
    f=path(j,s,early)
    if writeout:
        assert not f.exists()
        write(f,out)
    else:
        orig=read(f)
        for mode in out:
            for k,r in out[mode]['rows'].items():
                assert orig[mode]['rows'][k]['binding']==r['binding'],(j,s,mode,k)
    print(j,s,[sum(v['result']['status']=='ok' for v in m['rows'].values()) for m in out.values()],flush=True)
if __name__=='__main__':
    early=sys.argv[1]!='audit'
    with concurrent.futures.ProcessPoolExecutor(6) as pool:
        stages=[int(sys.argv[1])] if early else range(4)
        args=[(j,s,early,'write' in sys.argv) for s in stages for j in jobs]
        list(pool.map(run,args))
