type t = int64_u array
external box : int64_u -> int64 = "%box_int64"
external unbox : int64 -> int64_u = "%unbox_int64"
external alloc : int -> int64_u -> t = "%makearray_dynamic"
external read : t -> int -> int64_u = "%array_safe_get"
external write : t -> int -> int64_u -> unit = "%array_safe_set"
external length : t -> int = "%array_length"
let make n = alloc n #0L
let get a i = box (read a i)
let set a i x = write a i (unbox x)
let copy a =
  let b = make (length a) in
  for i = 0 to length a - 1 do write b i (read a i) done;
  b
