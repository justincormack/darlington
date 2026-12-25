"""Independent ephemeral CLI turns. Archive only the designated submission and observable events."""
from common import *
import concurrent.futures, signal, gzip
def dispatch(job):
    k,task,arm,budget=[job[x] for x in ['id','task','arm','budget']]
    out=D/'runs'/k
    if (out/'result.json').exists():return
    out.mkdir(parents=True)
    w=W/k
    w.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='derive-') as tmp:
        d=Path(tmp)
        costs=packet(d,task,arm)
        orig=hashes(d)
        if k.startswith('s'):
            assert orig==read(D/'freeze.json')['packets'][task+arm]
        sol=d/'Solution.lean'
        env={a:b for a,b in os.environ.items() if a not in ('W','E','OLDPWD','LEAN_PATH')}
        env['PWD']=str(d)
        prompt=(E/'prompt.txt').read_text().format(budget=budget)
        cmd=['codex','exec','--ephemeral','--json','--sandbox','workspace-write','--skip-git-repo-check',prompt]
        snapshots=[]
        prev=None
        launch=time.time_ns()
        start=time.monotonic()
        elapsed=lambda:round(time.monotonic()-start,4)
        with (w/'events').open('wb') as log,(w/'stderr').open('wb') as err:
            proc=sp.Popen(cmd,cwd=d,env=env,start_new_session=True,stdout=log,stderr=err,stdin=sp.DEVNULL)
            while True:
                done=proc.poll() is not None
                try:body=sol.read_bytes() if sol.is_file() and not sol.is_symlink() else b''
                except FileNotFoundError:body=b''
                ts=elapsed()
                if ts>budget:
                    if not done:
                        os.killpg(proc.pid,signal.SIGKILL)
                        proc.wait()
                    break
                if body!=prev and (body or prev is not None):
                    snapshots.append([ts,digest(body)])
                    (w/f'{len(snapshots)}.lean').write_bytes(body)
                    prev=body
                if done:break
                time.sleep(.05)
        duration=elapsed()
        events=[]
        usage=thread=None
        for line in (w/'events').read_text().splitlines():
            try:x=json.loads(line)
            except ValueError:continue
            if x['type']=='thread.started':thread=digest(x['thread_id'].encode())
            if x['type']=='turn.completed':usage=x['usage']
            if x['type']=='item.completed':
                item=x['item']
                if item['type']=='command_execution':
                    events.append([item['command'],item.get('exit_code'),item.get('aggregated_output','')])
                if item['type']=='agent_message':events.append([item['text']])
        obs=dict(events=events,sources=[(w/f'{j+1}.lean').read_text() for j in range(len(snapshots))])
        obs['events']=json.loads(json.dumps(events).replace(str(d),'.'))
        archive=gzip.compress(json.dumps(obs,ensure_ascii=False).encode(),mtime=0)
        (out/'observations.json.gz').write_bytes(archive)
        changed=[a for a in orig if not (d/a).is_file() or digest((d/a).read_bytes())!=orig[a]]
        result=dict(**job,launch=launch,elapsed=duration,timeout=ts>budget,status=proc.returncode,
                    costs=costs,thread=thread,usage=usage,snapshots=snapshots,changed=changed,
                    archive=digest(archive),initial=orig)
        save(out/'result.json',result)
        print(time.strftime('%T'),k,task,arm,duration,len(snapshots),proc.returncode,changed,flush=True)
        if not thread or (not usage and not result['timeout']):raise RuntimeError(k)
if __name__=='__main__':
    if 'pilot' in sys.argv or 'rotation' in sys.argv:
        jobs=[dict(id=f'p{i}',arm='A',budget=150,task=t) for i,t in enumerate(['fusion','prefix','prefix'],1)]
        if 'rotation' in sys.argv:jobs=[dict(id=f'p{i}',arm='A',budget=150,task='shift') for i in (4,5,6)]
        with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(dispatch,jobs))
    elif 'score' in sys.argv:
        frozen=read(D/'freeze.json')
        assert all(digest((E/f).read_bytes())==h for f,h in frozen['files'].items())
        with concurrent.futures.ThreadPoolExecutor(frozen['parallel']) as pool:
            for block in frozen['blocks']:
                list(pool.map(dispatch,block))
