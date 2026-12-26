import json, math, os, random, re, shutil, statistics as st, subprocess as sp, sys, tempfile, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parents[1]/'.lake/e26'
os.environ['W']=str(WORK)
sys.path.append(str(ROOT.parent/'23-property-discovery'))
from session import read,write,sha,table,records,session
DATA=ROOT/'data'
TASKS=['lookup','pipeline']
FAMILIES={'lookup':dict(sorted='sorted vector and binary search per key',
  hash='hash table, standard HashMap or open addressing',direct='dense 262144 entry table indexed by key',
  bucket='fixed high or low bit buckets, scan matching bucket for key',merge='sort rows then sort queries, merge and restore order'),
  'pipeline':dict(fused='single pass direct conditional updates to output',
  neutral='unconditional scatter of zero contribution for rejected rows',
  banks='two or more independent group histograms, then combine',
  selected='materialise accepted rows, then aggregate in separate pass',
  columns='transpose input to columns before filtering and aggregation')}
def distribute(jobs,fn):
    jobs=list(jobs)
    for i in range(0,len(jobs),4):
        wave=jobs[i:i+4]
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(fn,wave,range(len(wave))))
def harness(d,t):
    for f in ['bench.rs','engine.rs','meter.rs']:shutil.copy(ROOT/f,d)
    shutil.copy(ROOT/t/'task.txt',d)
    (d/'task').write_text(t)
def seeds(t,cpu):
    key='seeds-'+t
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        harness(d,t)
        names=FAMILIES[t]
        msg='''Independent Rust experiment. Use only this folder, no outside information or network, delegation, or modifications to supplied files. Time limit 180 seconds incl commands from launch, check python3 -c 'import time;print(time.monotonic()-float(open("origin").read()))'. Read task.txt and engine.rs. Write five independent conventional safe Rust solutions to task.txt, each as a separate file named below. Preserve the indicated strategy family. Include two usable local tuning parameters as standalone lines const K: usize = 4; and const ALT: bool = false; where practical. Every K in 1,2,4,8 and either ALT must work exactly. Do not specialise for test inputs. Avoid global state and unsafe. You may check with cp NAME.rs candidate.rs; rustc --edition=2021 --cfg '''+t+''' --crate-type rlib engine.rs && rustc --edition=2021 --cfg '''+t+''' --extern engine=libengine.rlib bench.rs && ./bench. Finish within time.\n'''+''.join(f'{k}.rs {v}\n' for k,v in names.items())
        r=session(d,key,msg,cpu,180,[k+'.rs' for k in names])
        write(DATA/(key+'.json.gz'),r)
        print(t,r['status'],list(r['watched']),flush=True)
if __name__=='__main__':distribute(TASKS,seeds)
