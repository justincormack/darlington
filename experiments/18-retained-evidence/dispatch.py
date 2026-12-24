"""One ephemeral Codex process per independent maintenance ticket."""
from packets import *
import tempfile, signal, concurrent.futures, threading, datetime
CMD=['codex','exec','--json','--ephemeral','--sandbox','workspace-write','--skip-git-repo-check']
def run(row):
    key=row['id']
    out=D/'sessions'/key
    if (out/'result.json').exists():return
    d=Path(tempfile.mkdtemp(prefix='sample-'))
    d.rmdir()
    fill(d,row['task'],row['group'])
    signature=load(D/'packets.json')[row['task']+'-'+row['group']]
    assert signature=={str(f.relative_to(d)):sha(f) for f in d.rglob('*') if f.is_file()}
    out.mkdir(exist_ok=False,parents=True)
    work=W/key
    work.mkdir(exist_ok=False)
    f=d/'update.rs'
    initial=f.read_bytes()
    launch=time.time_ns()
    start=time.monotonic_ns()
    def elapsed():return (time.monotonic_ns()-start)/1e9
    edits=[]
    process_env={k:v for k,v in os.environ.items() if k not in ['W','E','H','OLDPWD']}
    process_env['PWD']=str(d)
    with (work/'events').open('wb') as events,(work/'stderr').open('wb') as err:
        p=sp.Popen(CMD+[(E/'prompt.txt').read_text()],stdout=events,stderr=err,
            stdin=sp.DEVNULL,env=process_env,cwd=d,start_new_session=True)
        expired=False
        last=initial
        while True:
            done=p.poll() is not None
            if elapsed()>=110 and not done:
                expired=True
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
                break
            if f.is_file() and not f.is_symlink():
                body=f.read_bytes()
                if body and body!=last:
                    edits.append([elapsed(),hashlib.sha256(body).hexdigest()])
                    last=body
            if done:break
            time.sleep(.05)
    duration=elapsed()
    (out/'update.rs').write_bytes(last)
    usage=None
    commands=[]
    final=''
    for line in (work/'events').read_text().splitlines():
        try:e=json.loads(line)
        except ValueError:continue
        if e['type']=='turn.completed':usage=e['usage']
        if e['type']!='item.completed':continue
        it=e['item']
        if it['type']=='command_execution':
            commands.append([it['command'].replace(str(d),'.'),it.get('exit_code')])
        if it['type']=='agent_message':final=it['text'].replace(str(d),'.')
    changed=[k for k,h in signature.items() if k!='update.rs' and (not (d/k).is_file() or sha(d/k)!=h)]
    info=dict(**row,launch=launch,elapsed=duration,timeout=expired,exit=p.returncode,
              usage=usage,commands=commands,edits=edits,final=final,changed=changed,sha=sha(out/'update.rs'))
    save(out/'result.json',info)
    print(time.strftime('%T'),key,row['group'],row['task'],round(duration,1),len(edits),len(commands),p.returncode,usage,flush=True)
    if not expired and not usage:raise RuntimeError(key)
    shutil.rmtree(d)
if __name__=='__main__':
    plan=load(D/'plan.json')
    assert plan==schedule()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for start in [0,16]:
            list(pool.map(run,plan[start:start+16]))
