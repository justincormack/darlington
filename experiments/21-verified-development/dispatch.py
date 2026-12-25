from common import *
import signal,concurrent.futures
def dispatch(j):
    k,stage,arm,budget=(j[f] for f in ['id','stage','arm','budget'])
    out=runpath(k)
    if (out/'session.json.gz').exists():return
    work=W/k
    work.mkdir()
    with tempfile.TemporaryDirectory(prefix='family-') as tmp:
        d=Path(tmp)
        setup(d,stage)
        sol=d/'Solution.lean'
        if stage=='stack':ticket='Build a bounded stack using a flat Array Nat and efficient end updates. Follow the relational contract in Spec.lean for all capacities. A pop removes at most one item.'
        elif stage=='batch':ticket='Upgrade the bounded array stack. Pop now removes up to n items. Provide a short forecast of what proofs survive in forecast.txt BEFORE editing Solution.lean. Spec.lean is updated.'
        else:
            from design import ticket_for
            ticket=ticket_for(d,j)
        if j.get('parent'):sol.write_text(submitted(j['parent']))
        prompt='\n'.join([(E/'prompt.txt').read_text().format(budget=budget),load(E/'arms.json')[arm],ticket])
        initial=files(d)
        drafts,forecast,events=[],[],[]
        if sol.exists():drafts.append([0,sol.read_text()])
        env={a:b for a,b in os.environ.items() if a not in ('W','E','OLDPWD','LEAN_PATH')}
        env['PWD']=str(d)
        args=['codex','exec','--ephemeral','--json','--sandbox','workspace-write','--skip-git-repo-check',prompt]
        launch=time.time_ns()
        start=time.monotonic()
        elapsed=lambda:round(time.monotonic()-start,4)
        with (work/'events').open('wb') as log,(work/'stderr').open('wb') as err:
            p=sp.Popen(args,cwd=d,env=env,start_new_session=True,stdout=log,stderr=err,stdin=sp.DEVNULL)
            while True:
                done=p.poll() is not None
                for path,seen in [(sol,drafts),(d/'forecast.txt',forecast)]:
                    try:b=path.read_text() if path.is_file() and not path.is_symlink() else ''
                    except (FileNotFoundError,UnicodeError):continue
                    ts=elapsed()
                    if ts<=budget and b!=(seen[-1][1] if seen else ''):seen.append([ts,b])
                if done or ts>budget:
                    if not done:
                        os.killpg(p.pid,signal.SIGKILL)
                        p.wait()
                    break
                time.sleep(.05)
        duration=elapsed()
        usage=thread=None
        for line in (work/'events').read_text().splitlines():
            try:v=json.loads(line)
            except ValueError:continue
            if v['type']=='thread.started':thread=sha(v['thread_id'])
            if v['type']=='turn.completed':usage=v['usage']
            if v['type']=='item.completed':
                it=v['item']
                if it['type']=='command_execution':
                    events.append([it['command'],it.get('exit_code'),it.get('aggregated_output','')])
                elif it['type']=='agent_message':events.append([it['text']])
        events=json.loads(json.dumps(events).replace(str(d),'.'))
        changed=[a for a,h in initial.items() if a!='Solution.lean' and (not (d/a).is_file() or sha((d/a).read_bytes())!=h)]
        result=dict(**j,launch=launch,elapsed=duration,timeout=ts>budget,status=p.returncode,thread=thread,
                usage=usage,drafts=drafts,forecast=forecast,events=events,changed=changed,initial=initial,prompt=prompt)
        gz(out/'session.json.gz',result)
        print(time.strftime('%T'),k,duration,len(drafts),p.returncode,changed,flush=True)
        if not thread or (not usage and not result['timeout']):raise RuntimeError(k)
if __name__=='__main__' and 'pilot' in sys.argv:
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for stage in ['stack','batch']:
            jobs=[dict(id=a+stage,stage=stage,arm=a,budget=150,parent=None if stage=='stack' else a+'stack') for a in 'ABCD']
            list(pool.map(dispatch,jobs))
if __name__=='__main__' and 'main' in sys.argv:
    plan=load(D/'freeze.json')
    assert all(sha((E/f).read_bytes())==h for f,h in plan['identity'].items())
    with concurrent.futures.ThreadPoolExecutor(plan['parallel']) as pool:
        for wave in plan['waves']:
            list(pool.map(dispatch,wave))
