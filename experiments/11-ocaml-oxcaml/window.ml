external get32 : bytes -> int -> int32 = "%caml_bytes_get32"
let () = assert (not Sys.big_endian)

type t = { buf : bytes; offset : int; length : int }

(* Called only after validation. One set of marks spans both calls. *)
let update cells marks v =
  for j = 0 to v.length - 1 do
    let i = Int32.to_int (get32 v.buf (v.offset + 4*j)) land 0xffffffff in
    (* VISIT *)
    if Bytes.get marks i = '\000' then begin
      let x = Cells.get cells i in
      Cells.set cells i (if x = -1L then x else Int64.succ x);
      (* WRITE *)
      Bytes.set marks i '\001'
    end
  done
