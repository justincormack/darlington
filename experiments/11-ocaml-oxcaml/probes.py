"""Run positive and negative controls before relying on OxCaml annotations."""
from tools11 import WORK, DATA, SWITCH, compiler, run, save, sha


cases = {
    'packed': ('let f (x : (int64, Bigarray.int64_elt, Bigarray.c_layout) Bigarray.Array1.t) = x.{0}', ''),
    'unboxed': ('let f (x : int64_u) = x', 'let g x = f (x : int64)'),
    'array': ('let f () : int64_u array = [| #1L |]', 'let g () : int64 array = f ()'),
    'local': ('''type view = { payload : bytes }
let use (v : view @ local) = Bytes.length v.payload
let f x = use (stack_ {payload=x}) + 1''', '''let saved = ref None
let bad (v : view @ local) = saved := Some v'''),
    'unique': ('''type t = { data : int }
let step : t @ unique -> t @ unique = fun x -> x
let f () = step {data = 1}''','let bad x = let y = step x in x, y'),
    'tail': ("""type view = { payload : bytes }
let use (v : view @ local) = Bytes.length v.payload""",
             'let f x = use (stack_ {payload=x})'),
    'field': ("""type t = { data : bytes }
let step : t @ unique -> t @ unique = fun x -> x""",
              'let f () = step {data = Bytes.empty}'),
    'zero': ('let[@zero_alloc] f x = x + 1', 'let[@zero_alloc] bad x = ref x'),
    'strict': ('let[@zero_alloc strict] f x = x + 1', 'let[@zero_alloc strict] bad x = ref x'),
}


def probe():
    rows, logs, info = [], [], []
    for arm, switch in SWITCH.items():
        d = WORK/('probe'+arm)
        d.mkdir(exist_ok=True)
        cmd = compiler(arm)
        info += [switch,run(cmd+['-config'],d).stdout,
                 run(['opam','list','--installed','--switch='+switch,'--columns=name,version','--short'],d).stdout]
        (d/'params.ml').write_text("""let () =
  let c = Gc.get () in
  Printf.printf "word size %d, minor heap %d, space overhead %d, verbose %d"
    Sys.word_size c.minor_heap_size c.space_overhead c.verbose
""")
        run(cmd+['params.ml','-o','params'],d)
        info += [run([d/'params'],d).stdout]
        for name,(good,bad) in cases.items():
            attempts = ['default','beta','alpha'] if arm=='B' else ['default']
            for level in attempts:
                flags = [] if level=='default' else ['-extension-universe',level]
                for kind,src in [('positive',good),('negative',good+'\n'+bad)]:
                    if kind=='negative' and (not bad or p.returncode):
                        break
                    (d/'probe.ml').write_text(src+'\n')
                    p = run(cmd+flags+['-c','probe.ml'],d,check=False)
                    rows.append([arm,name,level,kind,p.returncode,sha(d/'probe.ml')])
                    if p.stderr:
                        logs += [' '.join(rows[-1][:4]),p.stderr.rstrip()]
                    if kind=='positive':
                        available = p.returncode==0
                if available:
                    break
    save('probes','arm case level input exit source',rows)
    (DATA/'diagnostics.txt').write_text('\n'.join(logs)+'\n')
    (DATA/'compilers.txt').write_text('\n'.join(s.rstrip() for s in '\n'.join(info).splitlines()).rstrip()+'\n')


if __name__=='__main__':
    probe()
