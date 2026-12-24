type t = { buf : bytes; offset : int; length : int }
val update : Cells.t -> bytes -> t -> unit
