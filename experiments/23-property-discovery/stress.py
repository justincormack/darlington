"""Unscored storage test. Rotate nine singleton runs around 100 long runs."""
import sys
from pathlib import Path
from ablation import sources
from tasks import build, source, run, counters, sha, DATA, WORK, read, write, tempfile

MAIN="""import Solution
def sample (front : Bool) (seed : Nat) : Words := Id.run do
  let singles := (Array.range 9).map fun j => (seed+j).toUInt32
  let mut long : Words := #[]
  for i in [:6100] do
    long := long.push (seed+9+i/61).toUInt32
  return if front then singles ++ long else long ++ singles

def main : IO Unit := do
  for front in [false, true] do
    for i in [:5] do
      let xs := sample front (1000*i)
      let out := target xs
      unless out.toList == encode xs.toList do
        throw <| IO.userError "incorrect runs"
"""

def programs():
    for k,a,fixed in sources():
        yield k,a['src']
        yield k+'-fixed',fixed

def collect():
    rows={}
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        for k,s in programs():
            path=Path(d)/k
            r=build(path,s,source('runs','Spec'),MAIN,'runs',True)
            run(path,'./bench')
            r['events']=counters(run(path,'./probe').stderr)
            rows[k]=r
    write(DATA/'stress.json.gz',rows)

def check():
    rows=read(DATA/'stress.json.gz')
    for k,s in programs():
        r=rows[k]
        assert r['ax'] and r['files']['Solution.lean']==sha(s) and r['files']['Main.lean']==sha(MAIN)
        ev=r['events']
        assert len(ev)==10 and all(x['live']==109 for x in ev)
        totals=[sum(x['slots'] for x in ev[i:i+5]) for i in (0,5)]
        limit=3*5*109+160
        print(k,*totals,'limit',limit)

if __name__=='__main__':
    if '--check' not in sys.argv:collect()
    check()
