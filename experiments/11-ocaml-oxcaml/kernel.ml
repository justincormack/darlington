(* LENGTH is 32768 in the main test. Vary the frequency of the
   opaque call while holding the input and number of words fixed. *)
let direct a start len =
  let sum = ref 0L in
  for i = start to start + len - 1 do
    sum := Int64.add !sum (Cells.get a i)
  done;
  !sum

let fused a start len chunk =
  let sum = ref 0L in
  for group = 0 to len / chunk - 1 do
    let lo = start + group * chunk in
    for i = lo to lo + chunk - 1 do
      sum := Int64.add !sum (Cells.get a i)
    done
  done;
  !sum

let call a start len chunk =
  let sum = ref 0L in
  for group = 0 to len / chunk - 1 do
    let lo = start + group * chunk in
    sum := Int64.add !sum (Reductions.sum a lo chunk)
  done;
  !sum

let slot a start len chunk =
  let s = Bytes.create 8 in
  let sum = ref 0L in
  for group = 0 to len / chunk - 1 do
    Reductions.store a (start + group * chunk) chunk s;
    sum := Int64.add !sum (Bytes.get_int64_le s 0)
  done;
  !sum

let write a start len _ =
  for j = start to start + len - 1 do
    Cells.set a j (Int64.lognot (Cells.get a j))
  done;
  Cells.get a start

(* EXTENSIONS *)
let versions = ["call",call; "slot",slot; "fused",fused;
                "direct",(fun a i n _ -> direct a i n) (* MORE *)]

let create n =
  let a = Cells.make n in
  for i = 0 to n-1 do Cells.set a i (Int64.lognot (Int64.of_int i)) done;
  a

let check () =
  let a = create 256 in
  for start = 0 to 7 do
    for n = 0 to 129 do
      let reference = Int64.of_int (-(n * (2*start+n+1) / 2)) in
      List.iter (fun (_,f) -> assert (f a start n (max 1 n) = reference)) versions
    done
  done

let () =
  check ();
  let len = 32768 in
  let a = create (len+1) in
  let reference = Int64.of_int (-(len * (len+3) / 2)) in
  let blank () = 0L in
  let batch f =
    let acc = ref 0L in
    for _ = 1 to 32 do acc := Int64.add !acc (Sys.opaque_identity (f ())) done;
    !acc
  in
  let allocated f =
    let a,b,c = Gc.counters () in
    ignore (batch f);
    let x,y,z = Gc.counters () in
    x -. a +. z -. c -. y +. b
  in
  try while true do
    let name,chunk = Scanf.sscanf (read_line ()) "%s %d" (fun n c -> n,c) in
    let k = if name = "write" then write else List.assoc name versions in
    let f () = k a 1 len chunk in
    let t = Unix.gettimeofday () in
    let h = batch f in
    let ns = (Unix.gettimeofday () -. t) *. 1e9 in
    if name = "write" then assert (h = -16L && direct a 1 len = reference)
    else assert (h = Int64.mul reference 32L);
    let words = (allocated f -. allocated blank) /. 32. in
    Printf.printf "%.0f %.2f %Lu\n%!" ns words h
  done with End_of_file -> ()
