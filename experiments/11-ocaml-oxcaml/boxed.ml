type t = int64 array
let make n = Array.make n 0L
let get (a : t) i = a.(i)
let set (a : t) i x = a.(i) <- x
let length = Array.length
let copy = Array.copy
