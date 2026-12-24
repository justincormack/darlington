"""Specialise only the stream caller. The observation oracle is shared."""
def policy(text,store,unique):
    if store=='copy':
        # Preserve Early's required sample, retaining its input needlessly.
        return text.replace('if caller = Required then begin',
                            'if caller <> Audit then begin')
    if store=='reuse':
        return text.replace('  let saved = ref []','''  let scratch =
    if caller = Required then Some (Cells.make (8*w)) else None in
  let saved = ref []''').replace('let previous = Cells.copy cells in',
        '''let previous = Option.get scratch in
        Bigarray.Array1.blit cells previous;''')
    assert store=='consume'
    # Give each stream a module-private handle. Only iteration changes,
    # including both choices of mode on the identical consuming API.
    start=text.index('  let cells = create',text.index('let stream '))
    loop=text.index('  for t = 0 to 5 do',start)
    stop=text.index('  done;',loop)
    setup=text[text.index('  let frames',start):loop]
    step=text[text.index('    let i =',loop):stop].rstrip()
    mode=' @ unique' if unique else ''
    field=' @@ aliased' if unique else ''
    return text[:start]+setup+f'''  let module Owner : sig
    type t
    val create : unit -> t{mode}
    val advance : t{mode} -> int -> t{mode}
  end = struct
    type t = {{ storage : Cells.t{field} }}
    let create () =
      let cells = create (8*w) in
      {{storage=(if checkpoint then Sys.opaque_identity cells else cells)}}
    let advance {{storage=cells}} t =
{step};
      {{storage=cells}}
  end in
  let rec loop i (current : Owner.t{mode}) =
    if i < 6 then loop (i+1) (Owner.advance current i)
  in
  loop 0 (Owner.create ());'''+text[stop+len('  done;'):]
