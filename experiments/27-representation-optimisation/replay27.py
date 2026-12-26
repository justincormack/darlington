"""Rebuild recorded candidates before reserve evaluation. No search decisions."""
from review27 import *
from fingerprint27 import fingerprint
resource.setrlimit(resource.RLIMIT_CORE,(0,0))

def replay(job):
    t,arm,v,b,cpu=job
    k=key(*job)
    os.sched_setaffinity(0,{cpu})
    src=result(k)
    assert src['changed'] in ([],['kernel.'+EXT[arm]]),src['changed']
    assert src['prompt']==message(*job)
    seen={}
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        f=packet(d,*job)
        assert f.read_text()==src['starter']
        rows=[]
        for i,a in enumerate([dict(src=src['starter'])]+src['attempts'],-1):
            digest=sha(a['src'].encode())
            if digest in seen:r=seen[digest]
            else:
                f.write_text(a['src'])
                r={'source':digest}
                try:
                    r.update(build(d,arm))
                except (ValueError,subprocess.TimeoutExpired) as e:
                    r['error']=str(e)
                if 'obj' in r:
                    r.update(fingerprint(d))
                    if arm in 'ST':
                        r['check']=check27.check(d/'kernel.o',d/'interface.json')
                seen[digest]=r
            if i!=-1:
                if a.get('obj')!=r.get('obj') or a.get('bin')!=r.get('bin'):
                    raise ValueError((k,i,'rebuild mismatch',a.get('error'),r.get('error')))
                if arm=='T': assert a.get('check')==r.get('check'),(k,i)
            rows.append(r)
    return rows

def replays():
    start=time.time()
    records={}
    with cf.ThreadPoolExecutor(4) as pool:
        for wave in waves():
            for j,v in zip(wave,pool.map(replay,wave)): records[key(*j)]=v
    write(DATA/'replay.json.gz',dict(start=start,wall=time.time()-start,records=records))

if __name__=='__main__':replays()
