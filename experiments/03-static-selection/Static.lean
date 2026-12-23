import Sparse.Proof
open Sparse

@[inline] def proven (xs : Values) (is : List Nat) (_ : Valid xs.size is) :=
  current xs is

theorem correct (xs : Values) (is : List Nat) (h : Valid xs.size is) :
    proven xs is h = snapshot xs is := equivalent xs is h
