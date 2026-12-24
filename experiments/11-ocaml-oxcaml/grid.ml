(* The caller supplies six scheduled frames or two deliveries of six
   external fragments. Bytes.length is capacity, not necessarily length. *)
type packet = { data : bytes; used : int }
type report = Scan of int | Pair of packet * packet | Ids of int array
type caller = Early | Required | Audit

let initial i =
  match i mod 127 with
  | 0 -> -1L
  | 1 -> -2L
  | _ -> Int64.(add (mul (of_int i) 6364136223846793005L) 1442695040888963407L)

let create n =
  let cells = Cells.make n in
  for i = 0 to n - 1 do Cells.set cells i (initial i) done;
  cells

let id p j = Int32.to_int (Bytes.get_int32_le p.data (1 + 4*j)) land 0xffffffff
let count p = p.used / 4

let materialise a b =
  let n = count a in
  Ids (Array.init (n + count b) (fun j -> if j < n then id a j else id b (j-n)))

let receive material wire =
  let n = Array.length wire in
  if n <> 6 && n <> 12 then failwith "frame count";
  let empty = { data = Bytes.empty; used = 0 } in
  let slots = Array.make 6 empty in
  let fill offset =
    for i = 0 to 5 do
      let src = wire.(i+offset) in
      let len = Bytes.length src in
      let old = slots.(i).data in
      let data = if Bytes.length old < len then Bytes.create len else old in
      Bytes.blit src 0 data 0 len;
      slots.(i) <- { data; used = len }
    done
  in
  fill 0;
  if n = 6 then
    Array.map (fun p ->
      if p.used <> 1 then failwith "frame count";
      Scan (Bytes.get_uint8 p.data 0)) slots
  else begin
    (* Keep the retained payload copy fixed even for materialised IDs. *)
    let first = Array.map (fun p -> {p with data = Bytes.copy p.data}) slots in
    fill 6;
    let a = Array.make 6 empty and b = Array.make 6 empty in
    let append p =
      if p.used = 0 then failwith "empty fragment";
      let t = Bytes.get_uint8 p.data 0 in
      if t >= 6 || p.used mod 4 <> 1 then failwith "fragment";
      if a.(t).used = 0 then a.(t) <- p
      else if b.(t).used = 0 then b.(t) <- p
      else failwith "fragment counts"
    in
    Array.iter append first;
    Array.iter append slots;
    Array.init 6 (fun i ->
      if material then materialise a.(i) b.(i) else Pair (a.(i), b.(i)))
  end

let increment cells i =
  let x = Cells.get cells i in
  Cells.set cells i (if x = -1L then x else Int64.succ x)

let scan cells w step =
  if step = 1 then
    for i = 0 to Cells.length cells - 1 do increment cells i done
  else if step <> 0 then
    for r = 0 to 7 do
      let x = ref (r*w) in
      while !x < (r+1)*w do
        increment cells !x;
        x := !x + step
      done
    done

let valid n i =
  (* VALIDATE *)
  i < n

let rec valid_packet n p j =
  j = count p || (valid n (id p j) && valid_packet n p (j+1))

let visit cells marks i =
  (* VISIT *)
  if Bytes.get marks i = '\000' then begin
    increment cells i;
    (* WRITE *)
    Bytes.set marks i '\001'
  end

let update_packet cells marks p =
  for j = 0 to count p - 1 do visit cells marks (id p j) done

let apply cells w frame =
  let n = Cells.length cells in
  match frame with
  | Scan step -> scan cells w step; true
  | Ids ids ->
      if not (Array.for_all (valid n) ids) then false
      else begin
        if Array.length ids > 0 then
          Array.iter (visit cells (Bytes.make n '\000')) ids;
        true
      end
  | Pair (a,b) ->
      if not (valid_packet n a 0 && valid_packet n b 0) then false
      else begin
        if count a + count b > 0 then begin
          let marks = Bytes.make n '\000' in
          update_packet cells marks a;
          update_packet cells marks b
        end;
        true
      end

let sum cells start len =
  let acc = ref 0L in
  for j = start to start + len - 1 do
    acc := Int64.add !acc (Cells.get cells j)
  done;
  !acc

let rows cells w = Array.init 8 (fun r -> sum cells (r*w) w)
let rectangles cells w left q t =
  Array.init q (fun j ->
    let first = (t+j) mod 3 in
    let acc = ref 0L in
    for r = first to first+5 do
      acc := Int64.add !acc (sum cells (r*w+left) (w-1))
    done;
    !acc)

let combine h x = Int64.(add (mul 31L h) x)
let vector n f = "[" ^ String.concat "," (List.init n f) ^ "]"
let word x = Printf.sprintf "%Lu" x
let values xs = vector (Array.length xs) (fun i -> word xs.(i))
let image a = vector (Cells.length a) (fun i -> word (Cells.get a i))
let show = function
  | Scan s -> string_of_int s
  | Ids ids -> vector (Array.length ids) (fun i -> string_of_int ids.(i))
  | Pair (a,b) ->
      vector (count a + count b) (fun i ->
        string_of_int (if i < count a then id a i else id b (i - count a)))

let observe material w wire =
  let frames = receive material wire in
  let cells = create (8*w) in
  let reports = vector 6 (fun t -> show frames.(t)) in
  let history = vector 6 (fun t ->
    let ok = apply cells w frames.(t) in
    (* INTERVAL *)
    Printf.sprintf "[%b,%s]" ok (image cells))
  in
  "[" ^ reports ^ "," ^ history ^ "]"

let stream trace checkpoint material caller w q left wire =
  let cells = create (8*w) in
  let cells = if checkpoint then Sys.opaque_identity cells else cells in
  let frames = receive material wire in
  let saved = ref [] and h = ref 0L in
  if trace then print_string "[[";
  for t = 0 to 5 do
    let i = (t+1)*w - 1 in
    if caller = Audit && (t = 0 || t = 2) then
      saved := Cells.copy cells :: !saved;
    let old, ok =
      if caller = Required then begin
        let previous = Cells.copy cells in
        let ok = apply cells w frames.(t) in
        Observer.sample previous i, ok
      end else begin
        let old = Cells.get cells i in
        let ok = apply cells w frames.(t) in
        old, ok
      end
    in
    let row = rows cells w in
    let rect = rectangles cells w left q t in
    if trace then Printf.printf "%s[%b,%Lu,%s,%s,%s]"
      (if t = 0 then "" else ",") ok old (image cells) (values row) (values rect);
    h := combine !h (if ok then Int64.succ old else old);
    h := Array.fold_left combine !h row;
    h := Array.fold_left combine !h rect
  done;
  let archives = List.rev !saved in
  List.iter (fun a -> h := Array.fold_left combine !h (rows a w)) archives;
  if trace then Printf.printf "],[%s],%Lu]\n"
    (String.concat "," (List.map image archives)) !h;
  !h
