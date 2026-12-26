"""Recheck every proposed argument against each linked placement."""
from authors import *
from infer import *
import resource
from pathlib import Path
keys='R1 H1 P2 H2 R3 H3 P1 P3 RT HT PT'.split()
def archive(k):return cli.read(D/'authors'/f'{k[:2]}.json.gz')
def logical(k):return json.loads(archive(k)['watched']['saved.json'])
def capture(k):
    a=archive(k)['watched']
    return float(a['saved.json.time'])-float(a['saved.'+assign[k[:2]][0]+'.time'])
def op(k):return 'bitmap' if k[1]=='T' else 'pair'
def hashfile(p):return sha(p.read_bytes())
def digest(x):return sha(json.dumps(x,sort_keys=True).encode())
def measure(fn):
    begin=time.perf_counter()
    cpu=time.process_time()
    try:v=fn()
    except Exception as err:v=dict(ok=False,reason=type(err).__name__+': '+str(err))
    return dict(wall=time.perf_counter()-begin,cpu=time.process_time()-cpu,
                rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**v)
def once(k,pad,mode,candidate):
    path=W/k/f'{pad}.so'
    def run():
        code=decode(path)
        if mode=='map':return dict(headers=candidate,**validate(code,op(k),candidate))
        return trial(code,op(k),candidate)
    a=measure(run)
    ident=dict(key=k,pad=pad,binary=hashfile(path),checker=hashfile(R/'check.py'),generator=hashfile(R/'infer.py'),
               mode=mode,proposal=candidate,contract=hashfile(R.parents[1]/'experiment-31-producer-evidence.md'),
               model=hashfile(R/'Model.lean'),build=digest(cli.read(D/'manifest.json')[k]))
    a['binding']=digest([ident,a['ok'],a.get('headers')])
    a['inputs']=ident
    return a

def pair(k,mode,candidate):
    batch=[once(k,pad,mode,candidate) for pad in (0,32)]
    return dict(batch=batch,ok=all(t['ok'] for t in batch),wall=sum(t['wall'] for t in batch),
                headers=batch[0].get('headers',{}))
def pack(rows):
    return dict(attempts=rows,**{a:rows[-1][a] for a in ('ok','headers')},wall=sum(r['wall'] for r in rows))
def index(path):return cli.read(D/path)
def automatic(k,route,old=None):
    rows=[]
    if old is not None and old['ok']:
        rows.append(pair(k,'map',old['headers']))
    if not rows or not rows[-1]['ok']:
        if route in 'CD':
            rows.append(pair(k,'facts',logical(k)))
        if not rows or not rows[-1]['ok']:rows.append(pair(k,'auto',[]))
    return pack(rows)
def run(k):
    if len(k)==2:
        routes={a:automatic(k,a) for a in 'AC'}
    else:
        first=index('first.json.gz')[k[:2]]
        routes={a:automatic(k,a,first[a]) for a in 'ACBD'}
    for a,v in routes.items():
        print(k,a,round(v['wall'],3),v['ok'],[t['batch'][0].get('reason','pass') for t in v['attempts']],flush=True)
    return routes
if __name__=='__main__':
    phase=sys.argv[1]
    out={k:run(k) for k in sys.argv[2:]}
    cli.write(D/(phase+'.json.gz'),out)
