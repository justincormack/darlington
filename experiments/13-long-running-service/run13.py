"""Launch a fresh server and collect the client rows and server counters."""
from build13 import *
import socket, contextlib, gzip
import numpy as np

def stats(s):
    s.sendall(b'stats\r\n')
    b=bytearray()
    while not b.endswith(b'END\r\n'):
        piece=s.recv(65536)
        assert piece
        b.extend(piece)
    return {k:int(v) for _,k,v in (x.split() for x in b.decode().splitlines()[:-1])
            if k in 'grow13 growbytes13 shrink13 get_key_hit get_key_miss item_evict item_expire item_dead_bytes item_current_bytes session_buffer_byte segment_evict segment_expire set_stored'.split()}

@contextlib.contextmanager
def server(a,workers=1,env=ENV):
    assert sha(W/a)==load('build-'+a)['sha']
    conf=(E/'service.toml').read_text().replace('threads = 1',f'threads = {workers}')
    (W/'active.toml').write_text(conf)
    with (W/'server.log').open('w') as log:
        p=sp.Popen(['taskset','-c','4,6,7',W/a,W/'active.toml'],cwd=W,env=env,stdout=log,stderr=log)
        try:
            info=Path('/proc')/str(p.pid)
            for _ in range(500):
                assert p.poll() is None,(W/'server.log').read_text()[:500]
                names={f.parent.name:f.read_text().strip() for f in info.glob('task/*/comm')}
                if len([n for n in names.values() if '_work_' in n])==workers:break
                time.sleep(.005)
            else: raise RuntimeError('workers did not start')
            for tid,n in names.items():
                os.sched_setaffinity(int(tid),{[4,6][int(n[-1])]} if '_work_' in n else {7})
            bound={l.split()[3] for l in cmd('ss','-nHltp').splitlines() if 'pid='+str(p.pid)+',' in l}
            assert bound=={'127.0.0.1:31992','127.0.0.1:31993'},bound
            yield p.pid
        finally:
            p.terminate()
            try: assert p.wait(timeout=5)==0
            except sp.TimeoutExpired:
                p.kill();p.wait();raise

def snap(pid,s,epoch):
    info=Path('/proc')/str(pid)
    data=stats(s)
    data['time']=round((time.monotonic_ns()-epoch)/1e9,5)
    data['rss']=int(re.search(r'VmRSS:\s+(\d+)',(info/'status').read_text())[1])
    data['cpu']=sum(int(x.read_text().split()[0]) for x in info.glob('task/*/schedstat'))
    data['sibling']=list(map(int,next(x for x in Path('/proc/stat').read_text().splitlines() if x.startswith('cpu12 ')).split()[1:9]))
    return data

def replay(pid,rate,secs,seed,mode,clients=2,idle=300,save_to=None):
    with socket.create_connection(('127.0.0.1',31993),2) as s:
        p=sp.Popen([W/'replay',str(rate),str(secs),str(seed),str(clients),str(idle),mode],
                   cwd=W,stdout=sp.PIPE,stderr=sp.PIPE,text=True)
        try:
            epoch=int(p.stdout.readline())
            samples=[snap(pid,s,epoch)]
            for sec in [*range(1,secs+2),secs+1+idle/2000]:
                time.sleep(max(0,epoch*1e-9+sec-time.monotonic()))
                samples.append(snap(pid,s,epoch))
            _,err=p.communicate(timeout=10)
            assert not p.returncode,err
            samples.append(snap(pid,s,epoch))
        finally:
            if p.poll() is None:p.kill();p.wait()
    assert not any(v for k,v in samples[-1].items() if 'evict' in k or 'expire' in k)
    x=np.empty(((secs+1)*rate,4),dtype='<u4')
    for i in range(clients):
        x[i::clients]=np.fromfile(W/f'rows{i}',dtype='<u4').reshape(-1,4)
    assert np.all(x[:,2]>=x[:,1])
    if save_to:
        np.save(W/(save_to+'.npy'),x)
    x=x[rate:]
    end=x[:,2]+np.arange(len(x),dtype='i8')*1000000000//rate
    def pcts(col):
        return [round(float(q)/1000,3) for q in np.percentile(col,[50,95,99,99.9,100])]
    return dict(rate=rate,secs=secs,seed=seed,mode=mode,clients=clients,idle=idle,
        samples=samples,completed=int((end<secs*1e9).sum()),drain_us=round(max(0,end.max()-secs*1e9)/1000,2),
        latency=pcts(x[:,2]),lag=pcts(x[:,1]),wire=pcts(x[:,2]-x[:,1]),
        late=int((x[:,2]>1000000).sum()),max_pending=int(x[:,3].max()),
        cpu_ns=round((samples[-3]['cpu']-samples[1]['cpu'])/len(x),2))

def trial(a,*args,workers=1,env=ENV,**kw):
    with server(a,workers,env) as pid:r=replay(pid,*args,**kw)
    r.update(arm=a,workers=workers)
    print(a,r['mode'],r['rate'],r['clients'],r['latency'],r['lag'][2],r['drain_us'],r['cpu_ns'],flush=True)
    return r

if __name__=='__main__':
    for v in sys.argv[1:]:
        a,mode,rate,clients=v.split('/')
        r=trial(a,int(rate),3,101,mode,int(clients))
        save('cal-'+v.replace('/','-'),r)
