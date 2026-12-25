import Task

def fresh {α : Type} (p : α → Bool) (a : Array α) := a.filter p

-- Distinct input list and preallocated output array with a write cursor.
def copyKept {α : Type} (p : α → Bool) (dst : Array α) (w : Nat) : List α → Array α
  | [] => dst.shrink w
  | x :: xs =>
    if p x then copyKept p (dst.setIfInBounds w x) (w+1) xs
    else copyKept p dst w xs
