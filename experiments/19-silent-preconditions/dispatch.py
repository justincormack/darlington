"""Ephemeral, independent issue presentations with timestamped evidence requests."""
from common import *
import signal, concurrent.futures, sys
def dispatch(row):
    key=row['id']
    pilot=key.startswith('p')
    out=D/('pilot' if pilot else 'sessions')/key
    if (out/'result.json').exists():return
    work=W/key
    work.mkdir()
    out.mkdir(parents=True)
    d=Path(tempfile.mkdtemp(prefix='fork-'))
    if pilot:calibration(d,row['task'])
    else:
        from packets import fill
        fill(d,row['task'],row['group'])
        assert files(d)==load(D/'packets.json')[row['task']+row['group']]
    name='service.rs' if pilot else 'dir.rs'
    initial=files(d)
    target=d/name
    body=target.read_bytes()
    (work/"start").write_bytes(body)
    edits=[]
    served={}
    cmd=['codex','exec','--ephemeral','--json','--sandbox','workspace-write','--skip-git-repo-check',
         (E/'prompt.txt').read_text()]
    env={k:v for k,v in os.environ.items() if k not in ['E','W','H','OLDPWD']}
    env['PWD']=str(d)
    launch=time.time_ns()
    start=time.monotonic()
    def elapsed():return round(time.monotonic()-start,4)
    with (work/'events').open('wb') as events,(work/'stderr').open('wb') as err:
        p=sp.Popen(cmd,cwd=d,env=env,start_new_session=True,stdout=events,stderr=err,stdin=sp.DEVNULL)
        expired=False
        while True:
            done=p.poll() is not None
            if elapsed()>=110 and not done:
                expired=True
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
                break
            if target.is_file() and not target.is_symlink():
                content=target.read_bytes()
                if content and content!=body:
                    body=content
                    edits.append([elapsed(),digest(content)])
                    (work/str(len(edits))).write_bytes(content)
            if row.get('group')=='R':
                for f in ['summary.md','Model.lean']:
                    if (d/('.ask-'+f)).exists() and f not in served:
                        served[f]=elapsed()
                        shutil.copyfile(M/f,d/f)
            if done:break
            time.sleep(.04)
    duration=elapsed()
    commands=[]
    final=''
    usage=None
    thread=None
    for line in (work/'events').read_text().splitlines():
        try:e=json.loads(line)
        except ValueError:continue
        if e['type']=='thread.started':thread=digest(e['thread_id'].encode())
        if e['type']=='turn.completed':usage=e['usage']
        if e['type']!='item.completed':continue
        it=e['item']
        if it['type']=='command_execution':
            commands.append([it['command'].replace(str(d),'.'),it.get('exit_code')])
        if it['type']=='agent_message':final=it['text'].replace(str(d),'.')
    changed=[k for k,h in initial.items() if k!=name and (not (d/k).is_file() or sha(d/k)!=h)]
    if pilot:(out/name).write_bytes(body)
    else:
        import difflib
        diff=''.join(difflib.unified_diff((work/'start').read_text().splitlines(True),
            body.decode().splitlines(True),fromfile='a/dir.rs',tofile='b/dir.rs'))
        (out/'change.patch').write_text(''.join('\n' if line==' \n' else line for line in diff.splitlines(True)))
    save(out/'result.json',dict(**row,thread=thread,launch=launch,elapsed=duration,timeout=expired,
        status=p.returncode,usage=usage,commands=commands,edits=edits,final=final,served=served,
        changed=changed,sha=digest(body),initial=initial[name]))
    print(time.strftime('%T'),row,duration,len(edits),served,p.returncode,flush=True)
    if not expired and not usage:raise RuntimeError(key)
    shutil.rmtree(d)
if __name__=='__main__':
    blocks=[[dict(id='p1',task='chunks'),dict(id='p2',task='parity')]] if 'pilot' in sys.argv else load(D/'plan.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for block in blocks:list(pool.map(dispatch,block))
