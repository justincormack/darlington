import Std

def pack {α : Type} (p : α → Bool) (a : Array α) (r w : Nat) : Nat → Array α
  | 0 => a.shrink w
  | k+1 =>
    if h : r < a.size then
      let x := a[r]
      if p x then pack p (a.setIfInBounds w x) (r+1) (w+1) k
      else pack p a (r+1) w k
    else a.shrink w

def target {α : Type} (p : α → Bool) (a : Array α) := pack p a 0 0 a.size

-- Only the returned array is observable. The stale suffix is discarded.
def Goal : Prop := ∀ {α : Type} (p : α → Bool) (a : Array α),
  (target p a).toList = a.toList.filter p
