let packet s =
  let digit c = if c <= '9' then Char.code c - 48 else Char.code c - 87 in
  if s = "-" then Bytes.empty else
    Bytes.init (String.length s / 2) (fun i ->
      Char.chr (16 * digit s.[2*i] + digit s.[2*i+1]))

let decode line =
  match String.split_on_char ' ' line with
  | w::frames -> int_of_string w, Array.of_list (List.map packet frames)
  | _ -> failwith "fixture"

let rec lines f =
  match read_line () with
  | s -> f s; lines f
  | exception End_of_file -> ()

let batch f n =
  let h = ref 0L in
  for _ = 1 to n do h := Int64.add !h (Sys.opaque_identity (f ())) done;
  !h

let timing f n =
  let start = Unix.gettimeofday () in
  let hash = batch f n in
  let stop = Unix.gettimeofday () in
  Printf.printf "%.0f %Lu\n%!" ((stop -. start) *. 1e9) hash

let allocation f n =
  Gc.full_major ();
  let a = Gc.quick_stat () in
  let mi,pr,ma = Gc.counters () in
  let hash = batch f n in
  let mi2,pr2,ma2 = Gc.counters () in
  let b = Gc.quick_stat () in
  let start = Unix.gettimeofday () in
  Gc.full_major ();
  let drain = Unix.gettimeofday () -. start in
  Printf.printf "%.0f %.0f %.0f %d %d %d %.0f %Lu\n%!"
    (mi2 -. mi) (pr2 -. pr)
    (ma2 -. ma) (b.minor_collections - a.minor_collections)
    (b.major_collections - a.major_collections) b.top_heap_words (drain *. 1e9) hash

let () =
  assert (Sys.word_size = 64);
  let arg i = Sys.argv.(i) in
  let material = arg 2 = "material" in
  if arg 1 = "observe" then lines (fun s ->
    let w, wire = decode s in
    match Grid.observe material w wire with
    | result -> print_endline result
    | exception Failure msg -> Printf.printf "%S\n" msg)
  else begin
    let w,wire = decode (read_line ()) in
    let caller = match arg 3 with
      | "early" -> Grid.Early | "required" -> Grid.Required | "audit" -> Grid.Audit
      | _ -> failwith "caller" in
    let q = int_of_string (arg 4) and left = int_of_string (arg 5) in
    let trace = arg 1 = "trace" in
    let stream () = Grid.stream trace (arg 6 = "checkpoint") material caller w q left wire in
    if trace then ignore (stream ())
    else lines (fun s ->
      let n = int_of_string s in
      if n < 0 then begin
        allocation (fun () -> 0L) (-n);
        allocation stream (-n)
      end else timing stream n)
  end
