"""Projection attempts, unchanged replay and corruption controls."""
from deliver import *
from copy import deepcopy
def inherited(k,p,record=None):
    f=file(k,p)
    args=[sys.executable,K/'check.py',f,'--symbol','work','--scan']
    cert=W/(k+str(p)+'.json')
    if record and record['receipt']['cert']:
        cli.write(cert,record['receipt']['cert'])
        args+=['--replay',cert]
    else:args+=['--emit',cert]
    start=time.monotonic()
    a=subprocess.run(args,text=True,capture_output=True,timeout=65)
    tm=time.monotonic()-start
    obs=json.loads(a.stdout)
    print(k,p,obs)
    receipt=dict(result=obs['result'],reason=obs.get('reason'),link=h(f),
        cert=cli.read(cert) if not a.returncode else None)
    if record:assert re.sub(r'tmp[^/]+/Replay','tmp/Replay',json.dumps(receipt,sort_keys=True))==re.sub(r'tmp[^/]+/Replay','tmp/Replay',json.dumps(record['receipt'],sort_keys=True))
    return dict(receipt=receipt,wall=tm,phases=obs)
def faults(k,source):
    # A warm exact-packet cache first requires a successful full replay.
    p=read('cases/'+k)
    result={'full':replay(k,source,p)}
    def cache_key(a):return cli.sha(json.dumps(a,sort_keys=True,separators=(',',':')))
    digest=cache_key(p)
    def test(label,a,expect=False):
        t=time.monotonic()
        hit=cache_key(a)==digest
        assert hit==expect
        result[label]=dict(hit=hit,wall=time.monotonic()-t)
    test('same',p,True)
    test('reordered',dict(reversed(list(p.items()))),True)
    for label,field in [('source','source'),('program','links'),('normalization','bc'),('tools','tools')]:
        a=deepcopy(p)
        a['stamp'][field]=None
        test(label,a)
    for field in ('Shuffle.lean','protocol.md'):
        a=deepcopy(p)
        a['stamp']['files'][field]='stale'
        test(field,a)
    a=deepcopy(p)
    a['mir']=a['mir'].split('\n',1)[1]
    test('truncated definitions',a)
    a=deepcopy(p)
    del a['decoded'][0][1][1]
    test('omitted instruction',a)
    if p['cert']:
        for label in ('wrong destination','wrong source','missing step','wrong lane','malformed','effect'):
            a=deepcopy(p)
            c=a['cert']
            if label.startswith('wrong') and label!='wrong lane':
                q=c['step']
                j=2 if label=='wrong destination' else 4
                q[j]=(q[j]+1)%16
                c.update(proof=theorem(q),effect=evidence(q))
            if label=='missing step':del c['step']
            if label=='wrong lane':
                c['proof']=re.sub(r' l j = Shuffle33',' ((l+1)%4) j = Shuffle33',c['proof'])
                assert c['proof']!=p['cert']['proof']
                f=W/(k+'Wrong.lean')
                f.write_text(c['proof'])
                run=subprocess.run(['lean',f],env=dict(os.environ,LEAN_PATH=str(W)),text=True,capture_output=True)
                assert run.returncode and any(reason in run.stdout.lower() for reason in ['mismatch','deterministic) timeout'])
                result['lean_error']=run.stdout[:900]
            if label=='malformed':c['proof']=''
            if label=='effect':c['effect']=c['effect'].replace('<16','<17')
            test(label,a)
    return result
if __name__=='__main__':
    if sys.argv[1]=='inherited':
        collect='collect' in sys.argv
        for k in keys[:3]:
            for p in [0,32]:
                name='projection/'+k+str(p)
                v=inherited(k,p,None if collect else read(name))
                if collect:write(name,v)
    if sys.argv[1]=='faults':
        model()
        src=cli.read(D/'source.json')
        for k in keys:
            q=faults(k,src[k])
            print(k,len(q),q['full'])
            if 'collect' in sys.argv:write('faults/'+k,q)
            else:
                old=read('faults/'+k)
                assert old.keys()==q.keys()
                for a,v in q.items():
                    if type(v)==dict:assert old[a]['hit']==v['hit']
