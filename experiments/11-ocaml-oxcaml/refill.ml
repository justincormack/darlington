(* Exercise the edited service callback with the same slot and stale capacity. *)
let () =
  let cells = Grid.create 128 and marks = Bytes.make 128 '\000' in
  let data = Bytes.create 9 in
  let expected = ref [] in
  for i = 0 to 99 do
    Bytes.set_uint8 data 0 (i mod 6);
    Bytes.set_int32_le data 1 (Int32.of_int i);
    Bytes.set_int32_le data 5 (Int32.of_int (i+1));
    let used = if i mod 2 = 0 then 9 else 5 in
    expected := Bytes.sub data 0 used :: !expected;
    Grid.update_packet cells marks { data; used }
  done;
  Bytes.fill data 0 9 'X';
  assert (!Grid.saved_reports = !expected);
  print_int (List.length !expected)
