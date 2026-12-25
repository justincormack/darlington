"""Materialise the common evidence by adapting archived Experiment 23 sources."""
import baseline
from ablation import sources
from mechanism import cases
from tasks24 import ROOT,PREV

old=PREV.parent/'23-property-discovery'
r=(old/'runs/Spec.lean').read_text()
c=(old/'compact/Spec.lean').read_text()
def names(s):
    return s.replace('Kernel','OldKernel').replace('Goal','OldGoal')
def save(t,start,spec):
    (ROOT/t/'Spec.lean').write_text(spec)
    (ROOT/t/'Start.lean').write_text(names(start))
src=next(sources())[1]['src']
start=src[:src.index('def reserve')]+'def reserve (_ : Words) : Nat := 32\n\n'+src[src.index('def target'):]
save('runs',start,names(r)+'''
-- New contract. The cap is positive. The active run already has extra+1 words.
abbrev Kernel := Nat → Words → Result

def finish (limit : Nat) (x : UInt32) (extra : Nat) : List UInt32 → List Run
  | [] => [(x,extra+1)]
  | y::ys =>
    if x = y ∧ extra+1 < limit then finish limit x (extra+1) ys
    else (x,extra+1) :: finish limit y 0 ys

def chunk (limit : Nat) : List UInt32 → List Run
  | [] => []
  | x::xs => finish limit x 0 xs

def Goal (f : Kernel) : Prop := ∀ limit, 0 < limit → ∀ xs, (f limit xs).toList = chunk limit xs.toList
''')
s=cases()['late']
helper=s[s.index('@[inline] def put'):s.index('def loop')].replace('@[inline] def put','@[noinline] def store').replace('put','store')
save('compact',s,names(c)+'\n'+helper+'''-- New contract. Perform indexed updates through the compiled store above.
abbrev Delivery := Result × Option Words
abbrev Kernel := Bool → UInt32 → Words → Delivery

def Goal (f : Kernel) : Prop := ∀ audit t xs,
  let out := f audit t xs
  let kept := xs.toList.filter (fun x => decide (x < t))
  out.1.1.toList = kept ∧ out.1.2 = kept.foldl (· + ·) 0 ∧
    out.2 = (if audit then some xs else none)
''')
