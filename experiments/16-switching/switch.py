"""Replay integration and activation locally. Shared prepared deliveries are keyed by release and choice."""
from validate import *
POLICIES='ABCLD'
N=5
def command(root,*args):
    env=dict(replay.ENV,GIT_AUTHOR_NAME='Replay',GIT_COMMITTER_NAME='Replay',
             GIT_AUTHOR_EMAIL='replay@example.invalid',GIT_COMMITTER_EMAIL='replay@example.invalid',
             GIT_AUTHOR_DATE='2026-01-01T00:00:00Z',GIT_COMMITTER_DATE='2026-01-01T00:00:00Z')
    return sp.check_output(['git','-c','commit.gpgSign=false','-c','core.hooksPath=/dev/null',*args],
                           env=env,cwd=root).decode().strip()
def repo(root):
    root.mkdir()
    command(root,'init','-q')
    command(root,'fetch','-q','--depth=31',replay.H.resolve().as_uri(),ORDER[-1])
    command(root,'checkout','-q','--detach',ORDER[0])

verified={}
def confirm(root,i,a):
    # Audit work stays outside the measured operations.
    tree=command(root,'write-tree')
    if tree not in verified:
        with tempfile.TemporaryDirectory(dir=W) as t:
            buf=sp.check_output(['git','archive',tree],cwd=root)
            sp.run(['tar','xf','-'],input=buf,cwd=t,check=True)
            verified[tree]=identity(files(Path(t)))
    assert verified[tree]==load(record(i,a))['tree'],(i,a,tree)
    return tree

def source(root,policy,row,first,original):
    e,i,a=row['epoch'],row['step'],row['choice']
    actions=[]
    def gitop(*args):
        actions.append(' '.join(args).replace(str(PATCH),'mapped.patch'))
        return command(root,*args)
    start=time.monotonic()
    if policy=='B':
        if row['release'] and e:
            gitop('merge','-q','--no-edit',ORDER[i])
        if row['switch']:
            if a=='R':
                gitop('revert','--no-edit',original)
            elif original:
                gitop('cherry-pick',original)
            else:
                gitop('apply','--index',str(PATCH))
                gitop('commit','-qm','Map immutable text directories')
                original=gitop('rev-parse','HEAD')
        state=a
    else:
        if row['release'] and e:
            gitop('checkout','-q','-f','--detach',ORDER[i])
        if first:gitop('apply','--index',str(PATCH))
        state='M' if policy=='C' or first or not row['release'] else 'R'
    elapsed=time.monotonic()-start if actions else 0
    tree=confirm(root,i,state)
    return original,dict(actions=actions,source_s=elapsed,state=state,git_tree=tree)

def deploy(root,i,mode,wrong=None):
    # The common checker validates an artifact once per activation, then runs a canary.
    a,flag=MODES[mode]
    expected=load(record(i,a))['sha']
    exe=binary(i if wrong is None else wrong,a)
    got=sha(exe)
    if got!=expected:return dict(accepted=False,sha=got,expected=expected)
    result=sp.run([exe,*BASE,*FLAGS[flag],'MARKER','src'],cwd=root,env=replay.ENV,capture_output=True)
    assert (result.returncode,result.stdout,result.stderr)==(0,b'src/log:1\n',b'')
    manifest=dict(mode=mode,step=i,sha=got,flags=FLAGS[flag])
    dump(root/'next.json',manifest)
    os.replace(root/'next.json',root/'active.json')
    return dict(accepted=True,**manifest)
def run():
    rng=random.Random(1645)
    seq=load(D/'schedule.json')
    for rep in range(N):
        dest=D/'runs'/f'{rep}.json'
        with tempfile.TemporaryDirectory(dir=W) as tmp:
            work=Path(tmp)
            for p in POLICIES:
                root=work/p
                if p in 'BCL':repo(root)
                (work/(p+'-job')/'src').mkdir(parents=True)
                (work/(p+'-job')/'src/log').write_text('MARKER\nother\n')
            original=None
            log=[]
            ready=set()
            for row in seq:
                i,e=row['step'],row['epoch']
                for p in rng.sample(POLICIES,len(POLICIES)):
                    mode='R' if p=='A' else row['choice']
                    if p=='D' and mode=='M':mode='F'
                    first=(p,i) not in ready and (mode=='M' or p=='C')
                    if first:ready.add((p,i))
                    r=dict(epoch=e,policy=p,step=i,mode=mode,prepare=first,source_s=0,activate_s=0)
                    if p in 'BCL' and (first or row['release'] or (p=='B' and row['switch'])):
                        original,op=source(work/p,p,row,first,original)
                        r.update(op)
                    job=work/(p+'-job')
                    if row['release'] or (p!='A' and row['switch']):
                        start=time.monotonic()
                        m=deploy(job,i,mode)
                        assert m['accepted']
                        r['activate_s']=time.monotonic()-start
                    m=load(job/'active.json')
                    assert (m['step'],m['mode'])==(i,mode)
                    r['sha']=m['sha']
                    log.append(r)
            drill=[]
            for p in rng.sample('BCLD',4):
                job=work/(p+'-job')
                previous=load(job/'active.json')
                start=time.monotonic()
                fail=deploy(job,30,'F' if p=='D' else 'M',wrong=21)
                assert not fail['accepted'] and load(job/'active.json')==previous
                reject=time.monotonic()-start
                start=time.monotonic()
                back=deploy(job,30,'R')
                assert back['accepted']
                drill.append(dict(policy=p,failed=fail,reject_s=reject,recover_s=time.monotonic()-start,back=back))
            dump(dest,dict(rep=rep,events=log,drill=drill))
            print(rep,'complete',flush=True)
if __name__=='__main__':run()
