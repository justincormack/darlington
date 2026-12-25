"""Retry a failed instrumentation build without changing the logical maskedIndex body."""
from performance import *
from design import schedule

def replay(body,stage):
    marker='def maskedIndex (c j : Nat) : Nat := j &&& (c - 1)'
    assert body.count(marker)==1
    text=body.replace(marker,'''def markedIndexForEvaluator (c j : Nat) : Nat :=
  dbgTrace "USE_MASK" fun _ => j &&& (c - 1)
@[implemented_by markedIndexForEvaluator]
'''+marker)
    text+="""
#eval show IO Unit from do
  for c in [0,1,2,3,4,7,8,9,15,16,17,31,32,33] do
    dbg_trace "BEGIN {c}"
    let ops := (List.range 96).flatMap fun i => [some i, some i, none]
    IO.println ((target c ops).1.length)
"""
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        setup(d,stage)
        (d/'Test.lean').write_text(text)
        p=lean(d,'Test.lean')
    if p.returncode:return {'error':p.stdout[:500]}
    counts={}
    for line in p.stdout.splitlines():
        if line.startswith('BEGIN '):c=int(line.split()[1]);counts[c]=0
        elif line=='USE_MASK':counts[c]+=1
    return dict(counts=counts,ok=len(counts)==14 and all((x>0)==(c>0 and c&(c-1)==0) for c,x in counts.items()))
def retry(k):
    for n,body in targets(k):
        path=runpath(k)/f'build{n}.json'
        if not path.exists():continue
        row=load(path)
        if 'error' not in row['dispatch'] or 'retry' in row:continue
        row['retry']=replay(body,k[2:])
        save(path,row)
        print(k,n,row['retry'].get('ok',row['retry'].get('error')),flush=True)
if __name__=='__main__':
    ks=[j['id'] for wave in schedule() for j in wave if j['stage'] in ['mask','port'] and (runpath(j['id'])/'grades.json.gz').exists()]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(retry,ks))
