"""Instantiate arithmetic lemmas with the definitions and external theorem of each finalist."""
from replay24 import *

def certificate(k):
    if k=='3A-runs':
        return '''import Solution
import Reservation

-- This policy allows an oversized request. Its fallback is modelled as an
-- exact rebuild. The compiled fallback must be checked separately.
theorem guarded (limit : Nat) (xs : Words) (shared : Nat → Bool)
    (fresh : ∀ i, 0 < i → shared i = false) :
    let k := reserve limit xs
    let r := (target limit xs).size
    (if k ≤ 3*r+32 then Budget.grow k shared r else Budget.grow r shared r) ≤ 3*r+32 :=
  Reservation.repair _ _ shared fresh
#print axioms guarded
'''
    request='reserve limit xs'
    pre=''
    extra=''
    if k=='2A-runs':
        request='reserve limit.toUSize xs'
        pre='(convert : limit.toUSize.toNat = limit)'
        extra='  rw [convert]\n'
    if k=='2B-runs':
        request='reserve xs limit'
        pre='(hne : 0 < xs.size)'
        extra='  have ceiling := Reservation.ceil_lower target answer limit hp xs hne\n'
    s=f'''import Solution
import Reservation

theorem checkedRequest (limit : Nat) (hp : 0 < limit) (xs : Words) {pre}
    (shared : Nat → Bool) (fresh : ∀ i, 0 < i → shared i = false) :
    Budget.grow ({request}) shared (target limit xs).size ≤ 3*(target limit xs).size+32 := by
  apply Reservation.safe _ _ _ shared fresh
  have lower := Reservation.lower target answer limit hp xs
  unfold reserve
{extra}  omega
#print axioms checkedRequest
'''
    if k in ('1A-runs','3C-runs'):
        s+='''
theorem singletonCase (xs : Words) : xs.size ≤ 3*(target 1 xs).size+32 := by
  have := Reservation.lower target answer 1 (by decide) xs
  rw [Nat.div_one] at this
  omega
#print axioms singletonCase
'''
    return s

def finalists():
    for k in JOBS:
        if task(k)=='runs':
            yield k,next(r['nominee'] for r in choices(k) if r['gate']=='V' and r['cut']==LIMIT)

def verify():
    start=time.monotonic()
    result={}
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        d=Path(tmp)
        shutil.copyfile(OUT/'runs/Spec.olean',d/'Spec.olean')
        for f in ['Bounds','Reservation']:
            shutil.copyfile(ROOT/(f+'.lean'),d/(f+'.lean'))
            run(d,'lean','-j1','-o',f+'.olean',f+'.lean')
        for k,n in finalists():
            shutil.copyfile(OUT/n/'Solution.olean',d/'Solution.olean')
            code=certificate(k)
            (d/'Verify.lean').write_text(code)
            s=time.monotonic()
            log=run(d,'lean','-j1','Verify.lean').stdout
            assert 'sorryAx' not in log and 'depends on axioms' in log
            result[k]=dict(candidate=n,source=sha((OUT/n/'Solution.lean').read_bytes()),code=code,
                           output=log,seconds=time.monotonic()-s)
    write(DATA/'certificates.json',dict(proofs=result,seconds=time.monotonic()-start))

def audit():
    x=read(DATA/'certificates.json')
    for k,n in finalists():
        r=x['proofs'][k]
        assert r['candidate']==n and r['code']==certificate(k)
        assert r['source']==next(b['source'] for b in meta(k) if b['id']==n)
        assert 'sorryAx' not in r['output']
        print(n,r['output'].splitlines()[-1])

if __name__=='__main__':
    if '--check' not in sys.argv:verify()
    audit()
