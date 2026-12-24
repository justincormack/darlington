let sum cells start len =
  let acc = ref 0L in
  for j = start to start + len - 1 do
    acc := Int64.add !acc (Cells.get cells j)
  done;
  !acc

(* Portable alternative. The caller owns one result slot. *)
let store cells start len slot =
  let acc = ref 0L in
  for j = start to start + len - 1 do
    acc := Int64.add !acc (Cells.get cells j)
  done;
  Bytes.set_int64_le slot 0 !acc
