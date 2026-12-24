"""An opaque grid handle. Can an independent client use a stale snapshot?"""
from clients import trial,record
from tools11 import WORK,compiler,run

TYPE='''open Bigarray
type buffer = (int64, int64_elt, c_layout) Array1.t
'''
ML=TYPE+'''type t = { storage : buffer MODE }
let make () =
  let storage = Array1.create int64 c_layout 1 in
  storage.{0} <- 7L;
  { storage }
let step {storage} =
  storage.{0} <- Int64.succ storage.{0};
  { storage }
let read t = t.storage.{0}
'''
MLI=TYPE+'''type t
val make : unit -> t MODE
val step : t MODE -> t MODE
val read : t -> int64
'''
CLIENT='''open Window
let () =
  let old = make () in
  let result = BODY in
  Printf.printf "%Ld" result
'''


def owners():
    for arm in 'AB':
        # A scoped callback exposes only an immutable sample.
        scoped=ML.replace('MODE','')+"""let run f =
  let old = make () in
  let old_sample = read old in
  f old_sample (read (step old))
"""
        for edit,body in [('scalar','old'),('consume','step old')]:
            yield trial(arm,'scoped',edit,scoped,
                'val run : (int64 -> int64 -> int64) -> int64',
                'open Window\nlet () = Printf.printf "%Ld" (run (fun old _ -> '+body+'))')
        for unique in ([False,True] if arm=='B' else [False]):
            api='unique' if unique else 'private'
            ml=ML.replace('MODE','@@ aliased' if unique else '')
            sig=MLI.replace('MODE','@ unique' if unique else '')
            for name,body in [
                ('successor','read (step old)'),
                ('stale','let _next = step old in read old'),
                ('twice','let _next = step old in read (step old)'),
                ('closure','let f () = read old in let _next = step old in f ()'),
                ('extract','old.storage.{0}')]:
                yield trial(arm,api,name,ml,sig,CLIENT.replace('BODY',body))
            leak=ml+'let wrap storage = {storage}\n'
            public=sig+'val wrap : buffer -> t '+('@ unique' if unique else '')+'\n'
            yield trial(arm,api,'leak',leak,public,TYPE+'''let () =
  let a = Array1.create int64 c_layout 1 in
  a.{0} <- 7L;
  let _next = Window.step (Window.wrap a) in
  Printf.printf "%Ld" a.{0}
''')


    # Require uniqueness of the Bigarray field itself.
    d=WORK/'deep'
    d.mkdir(exist_ok=True)
    header=TYPE+'type t = { storage : buffer }\n'
    init='let make () : t @ unique = {storage=Array1.init int64 c_layout 1 (fun _ -> 7L)}\n'
    for test,body in [
        ('init',init),
        ('initial_write',ML[ML.index('let make'):ML.index('let step')]
            .replace('let make () =','let make () : t @ unique =')),
        ('update',init+"""let step ({storage} : t @ unique) : t @ unique =
  storage.{0} <- Int64.succ storage.{0};
  {storage}
""")]:
        (d/'deep.ml').write_text(header+body)
        p=run(compiler('B')+['-c','deep.ml'],d,check=False)
        assert (not p.returncode)==(test=='init'),p.stderr
        yield ['B','deep',test,'reject' if p.returncode else 'ok','-'],p.stderr


if __name__=='__main__':
    record('handles',owners())
