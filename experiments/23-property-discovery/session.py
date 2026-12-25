"""Ephemeral CLI sessions. Only the packet and supplied directory are visible by protocol."""
import concurrent.futures as cf
import csv, gzip, hashlib, json, os, random, signal, subprocess, tempfile, time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/'22-verified-optimisation-search'
DATA=ROOT/'data'
WORK=Path(os.getenv('W',ROOT.parents[1]/'.lake/lean23')).resolve()
OLD=WORK.parent/'lean22/scored'
TOOL=(ROOT.parents[1]/'lean-toolchain').read_text().strip()

def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def write(path,x):
    path.parent.mkdir(exist_ok=True,parents=True)
    b=(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1)+'\n').encode()
    path.write_bytes(gzip.compress(b,mtime=0) if path.suffix=='.gz' else b)
def read(path):return json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes())
def table(path,rows):
    rows=list(rows)
    with path.open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def records(path):
    with path.open() as f:return list(csv.DictReader(f))
def files(d):return {p.name:sha(p.read_bytes()) for p in d.iterdir() if p.is_file()}

def session(d,key,prompt,cpu,limit,watch):
    work=WORK/'cli'/key
    work.mkdir(parents=True,exist_ok=True)
    initial=files(d)
    env={k:v for k,v in os.environ.items() if k not in ('D','H','P','W','OLDPWD','LEAN_PATH','PYTHONPATH')}
    env.update(ELAN_TOOLCHAIN=TOOL,PWD=str(d))
    cmd=['taskset','-c',str(cpu),'codex','exec','--ephemeral','--json','--sandbox','workspace-write','--skip-git-repo-check',prompt]
    start=time.time_ns()
    origin=time.monotonic()
    (d/'origin').write_text(str(origin))
    initial['origin']=sha(str(origin))
    with (work/'events').open('wb') as o,(work/'err').open('wb') as e:
        p=subprocess.Popen(cmd,cwd=d,env=env,stdin=subprocess.DEVNULL,stdout=o,stderr=e,start_new_session=True)
        try:p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid,signal.SIGKILL)
            p.wait()
    elapsed=time.monotonic()-origin
    commands=[]
    usage=thread=None
    for line in (work/'events').read_text().splitlines():
        try:event=json.loads(line)
        except ValueError:continue
        if event['type']=='thread.started':thread=sha(event['thread_id'])
        if event['type']=='turn.completed':usage=event['usage']
        if event['type']=='item.completed':
            it=event['item']
            if it['type']=='command_execution':commands.append([it['command'],it.get('exit_code'),it.get('aggregated_output','')])
            if it['type']=='agent_message':commands.append([it['text']])
    watched={f:(d/f).read_text() for f in watch if (d/f).is_file() and not (d/f).is_symlink()}
    after=files(d)
    return dict(key=key,prompt=prompt,initial=initial,changed=[k for k in initial if initial[k]!=after.get(k)],
                cpu=cpu,start=start,elapsed=elapsed,limit=limit,status=p.returncode,usage=usage,thread=thread,
                commands=json.loads(json.dumps(commands).replace(str(d),'.')),watched=watched)
