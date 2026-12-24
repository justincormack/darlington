type t = bytes
let make n = Bytes.create (n * 8)
let get a i = Bytes.get_int64_le a (i * 8)
let set a i x = Bytes.set_int64_le a (i * 8) x
let length a = Bytes.length a / 8
let copy = Bytes.copy
