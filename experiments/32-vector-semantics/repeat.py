"""Offline checks of frozen evidence. Does not run archived author code."""
from measure import *
from probe import check
import statistics
def trial():
    scale(3)
    f=build.W/'3/0.so'
    a,b=loops(decode(f)[0])[0]
    for p in sorted((D/'contrast').glob('*.gz')):
        q=cli.read(p)
        h=json.loads(q['watched']['answer.json'])['T']
        u=check(f,a,b,True,h,False)
        print(p.stem,u['ok'],u.get('error',''),round(q['elapsed'],2),len(h['proof']))
        yield dict(session=q['key'],proof=u)
def replay():
    for n in [1,2,4,8]:scale(n)
    for s in ['public','scale','contrast','faults']:
        rows=cli.read(D/f'lean-{s}.json.gz')
        for r in rows if type(rows)==list else [rows]:
            if r['result']!='expression':continue
            k,p=r['key'],r['pad']
            f=build.W/('3' if k=='T' else k[1:])/'0.so' if k[0] in 'Tu' else path(k,p)
            assert sha(f.read_bytes())==r['sha']
            with tempfile.TemporaryDirectory() as td:
                cert=Path(td)/'claim.json'
                cli.write(cert,r['certificate'])
                cmd=['python3','kernel/check.py',str(f),'--start',str(r['start']),'--replay',str(cert)]
                t=time.perf_counter()
                out=json.loads(subprocess.check_output(cmd))
                assert out['result']=='expression' and out['vector_ops']==r['vector_ops']
                yield dict(key=k,pad=p,wall=time.perf_counter()-t,**out)
def startup():
    for _ in range(5):
        t=time.perf_counter()
        subprocess.run(['python3','kernel/check.py','--help'],check=True,capture_output=True)
        u=time.perf_counter()
        subprocess.run(['lean','--stdin'],input=b'',check=True,capture_output=True)
        yield dict(python=u-t,lean=time.perf_counter()-u)
if __name__=='__main__':
    r=list(trial())
    if 'record' in sys.argv:
        cli.write(D/'contrast-checks.json',r)
        cli.write(D/'rechecks.json',dict(startup=list(startup()),replay=list(replay())))
    else:
        for new,old in zip(r,cli.read(D/'contrast-checks.json'),strict=True):
            assert new['proof']['binding']==old['proof']['binding']
        print(len(list(replay())),'expression certificates replayed')
