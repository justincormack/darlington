open Bigarray
type t = (int64, int64_elt, c_layout) Array1.t
let make n = Array1.create int64 c_layout n
let get (a : t) i = a.{i}
let set (a : t) i x = a.{i} <- x
let length (a : t) = Array1.dim a
let copy a =
  let out = make (length a) in
  Array1.blit a out;
  out
