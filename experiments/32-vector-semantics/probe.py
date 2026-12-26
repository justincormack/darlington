"""Cross-check public controls and machine claims under frozen local premises."""
from public import *
import resource,signal
from collections import defaultdict

def check(f,a,b,pair,h,certificate):
    t=time.perf_counter()
    cpu=time.process_time()
    def alarm(*_):raise TimeoutError('cap')
    signal.signal(signal.SIGALRM,alarm)
    signal.alarm(15)
    key=dict(file=sha(f.read_bytes()),checker=sha((R/'verify.py').read_bytes()),decoder=sha((R/'kit.py').read_bytes()),
             contract=sha((R/'Group.lean').read_bytes()+(R/'contract.md').read_bytes()),premises=digest(h),
             region=[a,b],pair=pair,certificate=certificate)
    try:
        out=verify(f,a,b,pair,h,certificate)
        result=dict(ok=True,out=out)
    except Exception as e:
        result=dict(ok=False,error=type(e).__name__+': '+str(e))
    finally:signal.alarm(0)
    return dict(**result,key=key,binding=digest([key,result]),wall=time.perf_counter()-t,cpu=time.process_time()-cpu,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

def faults():
    out={}
    for row in cli.read(R/'faults/manifest.json'):
        k=row['key']
        f=path('!'+k)
        assert sha(f.read_bytes())==row['sha256']
        r=check(f,96,342,True,maps['R1'],False)
        assert not r['ok'] or row['local']=='valid',k
        out[k]=r
    print('accepted', [k for k,v in out.items() if v['ok']])
    return out
def attempts(stage):
    records={}
    reg=cli.read(D/'regions.json')
    for p in sorted((D/'jobs').glob('*-'+stage+'.json.gz')):
        q=cli.read(p)
        assert set(q['changed'])<=set(['derive.py'])
        key=q['key'].split('-')[0]
        try:results=json.loads(q['watched']['answer.json'])
        except Exception:results={}
        records[key]={}
        for k in json.loads((D/'stages.json').read_text())[stage]:
            a,b,op=reg[k]
            h=results.get(k,{})
            mode=h.get('level','absent')
            rows=[check(path(k,pad),a,b,op=='pair',h,key[0]=='V') for pad in [0,32]] if mode=='group' else []
            records[key][k]=dict(level=mode,rows=rows)
            print(key,k,mode,(rows or [{}])[0].get('error','ok' if rows else '-'))
    return records
if __name__=='__main__':
    stage=sys.argv[1]
    out=faults() if stage=='faults' else attempts(stage)
    dest=D/f'proof-{stage}.json.gz'
    if 'write' in sys.argv:cli.write(dest,out)
    else:
        def binds(v):
            if isinstance(v,list):return list(map(binds,v))
            if type(v)!=dict:return v
            return v['binding'] if 'binding' in v else {k:binds(x) for k,x in v.items()}
        assert binds(out)==binds(cli.read(dest))
