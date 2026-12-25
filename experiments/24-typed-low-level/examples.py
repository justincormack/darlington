"""Prepare the held-back reference implementations and deliberate defects."""
from tasks24 import *
from ablation import sources

def compact(early=False):
    s=text('compact','Start')
    s=s[:s.index('@[inline] def put')]+s[s.index('def loop'):]
    s=s.replace('put','store').replace('target','work').replace('answer','work_ok')
    if early in (1,2):
        stmt='    let b := store a i j (by omega) (by omega)\n'
        s=s.replace('  '+stmt,'').replace('    if x < t then',stmt+'    if x < t then')
    if early==2:
        # A separately kept rollback value. The static result is still the update.
        s=s.replace('def loop', """@[noinline] def choose (keep : Bool) (old new : Words) := if keep then new else old

def loop""").replace('let b := store a i j (by omega) (by omega)','let b := choose (decide (x < t)) a (store a i j (by omega) (by omega))').replace('simp [b,hn,store_eq]','simp [b,choose,hn,store_eq]; split <;> simp [hn]').replace('simpa [store_eq','simpa [choose,store_eq')
    out=s+'''
def target : Kernel := fun audit t xs =>
  (work t xs, if audit then some xs else none)

theorem answer : Goal target := by
  intro audit t xs
  exact ⟨(work_ok t xs).1, (work_ok t xs).2, rfl⟩
'''

    if early==3:
        out=out.replace('(work t xs, if audit then some xs else none)','if audit then (work t xs, some xs) else (work t xs, none)').replace('  exact ⟨(work_ok','  cases audit <;> exact ⟨(work_ok')
    return out

def runs(adaptive=False):
    s=text('runs','Start')
    s=s.replace('OldGoal','Goal').replace('OldKernel','Kernel').replace('fun xs =>','fun limit xs =>')
    for f in ('go','correct'):
        s=s.replace(f+' xs',f+' limit xs').replace(f+' (xs',f+' (limit : Nat) (xs')
    s=s.replace('if x = y then','if x = y ∧ i.toNat-e.toNat < limit then').replace('finishRuns x','finish limit x')
    s=s.replace('[go]','[go]').replace('by_cases hx : x = y','by_cases hx : x = y ∧ i.toNat-e.toNat < limit')
    s=s.replace("have heq : x = xs[i.toNat]'(hn ▸ hi) := hx","have heq : x = xs[i.toNat]'(hn ▸ hi) := hx.1\n      have lt := hx.2")
    s=s.replace("have heq : x ≠ xs[i.toNat]'(hn ▸ hi) := hx","have heq : ¬ (x = xs[i.toNat]'(hn ▸ hi) ∧ i.toNat-e.toNat < limit) := hx")
    s=s.replace('finishRuns','finish').replace('encode xs','chunk limit xs').replace(', encode]',', chunk]').replace('hl,encode','hl,chunk').replace('intro xs','intro limit _ xs')
    s=s.replace('simpa [y,heq,sub,show','simpa [y,heq,← sub,lt,show',1).replace('simpa [y,heq,sub,show','simpa [y,heq,← sub,show')
    s=s.replace('i.toNat-e.toNat < limit','(i-e).toNat < limit')
    if adaptive==1:
        a=next(sources())[1]['src']
        s=s.replace('def reserve (_ : Words) : Nat := 32',a[a.index('def reserve'):a.index('def target')])
    if adaptive==2:
        s=s.replace('def reserve (_ : Words) : Nat := 32','def reserve (_ : Words) : Nat := 64')
    if adaptive==3:
        s=s.replace('def reserve (_ : Words) : Nat := 32','def reserve (limit : Nat) (xs : Words) : Nat := (chunk limit xs.toList).length').replace('(reserve xs)','(reserve limit xs)')
    return s

def build(t,name,src):
    d=WORK/name
    r=build_native(d,t,src)
    return r

def build_native(d,t,src):
    return __import__('native').build(d,src,spec(t),main(t,'train'),t,True,False)

if __name__=='__main__':
    for t in TASKS:
        for v in range(4):
            s=globals()[t](v)
            k=t+str(int(v))
            try:
                build(t,k,s)
                for seed in [0,SEEDS['train'][0]]:
                    print(k,seed,check(run(WORK/k,'./bench',str(seed)),t,'train',seed)[:4])
            except Exception as e:raise RuntimeError(k) from e
