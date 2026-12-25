"""Frozen, timed CLI trials. See protocol.md before use."""
import concurrent.futures
import tempfile
import signal
import sys
from tickets import *


def freeze():
    paths=[ROOT/p for p in ['common.py','controls.py','oracle.py','tickets.py','launch.py','protocol.md',
                            'compact/Baseline.lean','library.py','compact/Fused.lean','compact/Reserve.lean',
                            'workers.py']]
    paths+=list(STUDY.glob('*.*'))+[PREVIOUS/'Check.in']
    paths+=[ROOT/t/p for t in TASKS for p in ['Spec.lean','Main.lean']]
    return dict(waves=schedule(),checkpoints=STEPS,toolchain=TOOLCHAIN,
                identity={os.path.relpath(p,ROOT):digest(p.read_bytes()) for p in paths},
                train=TRAIN,reserve=RESERVE,lengths=LENGTHS,
                sums={t:{k:sums(t,k) for k in LENGTHS} for t in TASKS},
                cli=subprocess.check_output(['codex','--version'],text=True).strip())


def archive(k):
    return RESULTS/(k+'.json.gz')


def read(k):
    return json.loads(gzip.decompress(archive(k).read_bytes()))


def dispatch(job):
    k=job['id']
    if archive(k).exists():
        return
    work=WORK/'sessions'/k
    work.mkdir(parents=True)
    with tempfile.TemporaryDirectory(prefix='experiment-') as tmp:
        d=Path(tmp)
        msg,cfg=packet(d,job)
        env={k:v for k,v in os.environ.items() if k not in ('W','E','OLDPWD','LEAN_PATH','PYTHONPATH')}
        env['PWD']=tmp
        watched={n:[] for n in ['Solution.lean','family.txt','notes.txt','tested.txt','verified.txt']}
        args=['taskset','-c',str(job['cpu']),'codex','exec','--ephemeral','--json',
              '--sandbox','workspace-write','--skip-git-repo-check',msg]
        initial={p.name:digest(p.read_bytes()) for p in d.iterdir()}
        launch=time.time_ns()
        origin=time.monotonic()
        elapsed=lambda:round(time.monotonic()-origin,5)
        cfg['origin']=origin
        (d/'ticket.json').write_text(json.dumps(cfg))
        initial['ticket.json']=digest((d/'ticket.json').read_bytes())
        with (work/'events').open('wb') as out,(work/'stderr').open('wb') as err:
            p=subprocess.Popen(args,cwd=d,env=env,start_new_session=True,stdout=out,stderr=err,stdin=subprocess.DEVNULL)
            while True:
                done=p.poll() is not None
                for name,versions in watched.items():
                    f=d/name
                    try:
                        text=f.read_text() if f.is_file() and not f.is_symlink() else ''
                    except (FileNotFoundError,UnicodeError):
                        continue
                    stamp=elapsed()
                    if stamp<=job['limit'] and text!=(versions[-1][1] if versions else ''):
                        versions.append([stamp,text])
                if done or elapsed()>job['limit']:
                    if not done:
                        os.killpg(p.pid,signal.SIGKILL)
                        p.wait()
                    break
                time.sleep(.05)
        seconds=elapsed()
        usage=thread=None
        commands=[]
        for line in (work/'events').read_text().splitlines():
            try:v=json.loads(line)
            except ValueError:continue
            if v['type']=='thread.started':thread=digest(v['thread_id'])
            if v['type']=='turn.completed':usage=v['usage']
            if v['type']=='item.completed':
                it=v['item']
                if it['type']=='command_execution':
                    commands.append([it['command'],it.get('exit_code'),it.get('aggregated_output','')])
                elif it['type']=='agent_message':
                    commands.append([it['text']])
        commands=json.loads(json.dumps(commands).replace(tmp,'.'))
        path=d/'attempts.jsonl'
        attempts=[]
        if path.exists():
            for l in path.read_text().splitlines():
                try:attempts.append(json.loads(l))
                except ValueError:print('incomplete record',k,flush=True)
        changed=[n for n,h in initial.items() if not (d/n).is_file() or digest((d/n).read_bytes())!=h]
        result=dict(**job,usage=usage,thread=thread,commands=commands,elapsed=seconds,
                    attempts=attempts,initial=initial,origin=origin,prompt=msg,launch=launch,
                    timeout=not done,status=p.returncode,watched=watched,changed=changed)
        archive(k).write_bytes(gzip.compress(json.dumps(result,ensure_ascii=False).encode(),mtime=0))
        print(time.strftime('%T'),k,seconds,p.returncode,len(attempts),sum(a['ok'] for a in attempts),changed,flush=True)
        if not thread or (not usage and done):
            raise RuntimeError(k)


if __name__=='__main__':
    if 'freeze' in sys.argv:
        assert not list(RESULTS.glob('*.json.gz'))
        save('study.json',freeze())
    if 'run' in sys.argv:
        plan=json.loads((DATA/'study.json').read_text())
        assert plan==json.loads(json.dumps(freeze()))
        RESULTS.mkdir(exist_ok=True)
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            for wave in plan['waves']:
                list(pool.map(dispatch,wave))
