external box : int64_u -> int64 = "%box_int64"
external unbox : int64 -> int64_u = "%unbox_int64"

(* Keep the loop fixed, change only the result. *)
let boundary cells start len =
  let acc = ref 0L in
  for j = start to start + len - 1 do
    acc := Int64.add !acc (Cells.get cells j)
  done;
  unbox !acc

(* Carry an unboxed word even through the recursive call. *)
let rec loop cells stop i (acc : int64_u) =
  if i = stop then acc
  else loop cells stop (i+1) (unbox (Int64.add (box acc) (Cells.get cells i)))

let raw cells start len = loop cells (start+len) start #0L
