"""One alias-lifetime edit and one reservation edit on proved discovery sources."""
from native import *
import sys

def cases():
    table={k:read(PREV/'data/trials'/f'{k}compact.json.gz')['attempts'] for k in ['1C','2B']}
    eager=table['1C'][43]['src']
    early='    let b := put a i j (by omega) (by omega)\n'
    late=eager.replace(early,'').replace('if x < t then loop t n','if x < t then\n  '+early+'      loop t n')
    full=table['2B'][8]['src']
    return dict(eager=eager,late=late,full=full,empty=full.replace('Array.emptyWithCapacity xs.size','Array.emptyWithCapacity 0'))

def harness():
    s=(PREV/'compact/Main.lean').read_text()
    s=s.replace('let k := kind / 2','let k : Nat := 1').replace('32765 + seed%7','seed')
    s=s[:s.index('  let t : UInt32 := if small')]+'  let t : UInt32 := 0x80000000\n'+s[s.index('  let xs := if small'):]
    return s.split('def run (')[0]+'''
def mainCase (args : List String) : IO Unit := do
  for k in [:2] do
    let (dt,z) ← trial k args[0]!.toNat! false
    IO.println s!"{k} {z} {dt}"
end Pilot
def main := Pilot.mainCase
'''

def prepare(pair):
    k,s=pair
    return k,build(WORK/'mechanism'/k,s,(PREV/'compact/Spec.lean').read_text(),harness(),'compact',True)

def test():
    with cf.ThreadPoolExecutor(4) as pool:meta=dict(pool.map(prepare,cases().items()))
    src=(PREV/'oracle.py').read_text().replace('32765+seed%7','seed')
    ns={}
    exec(src,ns)
    os.sched_setaffinity(0,{4})
    rows=[]
    rng=random.Random(232)
    for n in (128,512,2048):
        expect=[ns['compact'](k,n,False) for k in (2,3)]
        for rep in range(-1,9):
            for name in rng.sample(list(meta),4):
                p=run(WORK/'mechanism'/name,'./probe' if rep<0 else './bench',str(n))
                out=[tuple(map(int,l.split())) for l in p.stdout.splitlines()]
                assert [z for _,z,_ in out]==expect
                if rep<0:meta[name][str(n)]=counters(p.stderr)
                for k,z,t in out:rows.append(dict(n=n,rep=rep,name=name,snapshot=k,ns=t))
    write(DATA/'mechanism.json',dict(meta=meta,rows=rows))

if __name__=='__main__':
    if '--check' not in sys.argv:test()
    x=read(DATA/'mechanism.json')
    for name,v in x['meta'].items():
        assert v['files']['Solution.lean']==sha(cases()[name]) and v['ax']
        for n in [128,512,2048]:
            print(name,n,[(c['shared'],c['copied'],c['grows'],c['slots'],round(st.median(r['ns'] for r in x['rows'] if r['name']==name and r['snapshot']==k and r['n']==n and r['rep']>0))) for k,c in enumerate(v[str(n)])])
