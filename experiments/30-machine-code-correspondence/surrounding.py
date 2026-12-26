"""Recheck full function submissions on both links and relevant boundary controls."""
from evaluate import *

def boundary(j,i):
    a=read(D/f'{j}-{i}.json.gz')
    src=a['watched'].get('checker.py','')
    if not src: return dict(error='empty')
    caseset=[i+'.0',i+'.32']+[r['name']+'.0' for r in records(ROOT/'faults/manifest.csv') if r['parent']==i]
    results={}
    for mode in ['blind','hint']:
        results[mode+'-local']=check(src,mode,caseset)
        # Thin adapter separate from the local checker. It preserves recursive
        # calls from whole to the author's original check function.
        t=time.monotonic()
        c=cpu()
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'checker.py').write_text(src)
            shutil.copy(ROOT/'batch.py',d)
            (d/'kit.py').write_text((ROOT/'kit.py').read_text().replace('checker.check(str(path),hint)','checker.whole(str(path),hint)'))
            inputs=[]
            ids={}
            for k,raw,h in cases(mode,caseset):
                name='obj'+str(len(inputs))
                (d/name).write_bytes(raw)
                inputs.append([name,h])
                ids[k]=dict(binary=sha(raw),hint=digest(h))
            (d/'inputs').write_text(json.dumps(inputs))
            subprocess.run([sys.executable,'-B','batch.py'],cwd=d,env=dict(os.environ,PYTHONHASHSEED='30'),timeout=120,check=True,capture_output=True)
            for k,r in zip(ids,read(d/'out'),strict=True):
                ids[k].update(r)
        results[mode+'-whole']=dict(version=sha(src),rows=ids,wall=time.monotonic()-t,cpu=cpu()-c)
    return results

def stable(out):
    for rec in out.values():
        for k,r in rec.items():
            del r['cpu'],r['wall']
            for t in r['rows'].values():del t['seconds']
    return out

if __name__=='__main__':
    f=D/'surrounding.json.gz'
    out={j+'-'+i:boundary(j,i) for j in ['T1','D1'] for i in ['packed','AD1']}
    for tag,rec in out.items():
        for k,r in rec.items():
            print(tag,k,[v for v,t in r['rows'].items() if t['result']['status']=='ok'])
    if 'write' in sys.argv:write(f,out)
    assert stable(out)==stable(read(f))
