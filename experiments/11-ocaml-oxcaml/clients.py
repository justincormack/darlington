"""Compile each client separately. Keep both successful executions and first errors."""
from tools11 import WORK, DATA, HERE, compiler, run, save
import sys
import shutil

VIEW = '''type t = { buf : bytes; offset : int; length : int }
'''
CLIENT = '''open Window
let saved = ref (fun () -> -1)
let observe (v : tMODE) =
  BODY
let () =
  let slot = Bytes.of_string "A" in
  let answer = observe (LOCAL{buf=slot;offset=0;length=1}) in
  Bytes.set slot 0 'B';
  Printf.printf "%d %d" answer (!saved ())
'''
FOLD = '''let fold f acc bytes =
  let result = ref acc in
  for j = 0 to Bytes.length bytes - 1 do
    result := f !result (Bytes.get_uint8 bytes j)
  done;
  !result
'''


def trial(arm,api,edit,ml,mli,source,flags=()):
    d=WORK/f'client-{arm}-{api}-{edit}'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    cmd=compiler(arm)+list(flags)
    (d/'window.ml').write_text(ml)
    (d/'window.mli').write_text(mli)
    (d/'client.ml').write_text(source)
    run(cmd+['-opaque','-c','window.mli','window.ml'],d)
    p=run(cmd+['window.cmx','client.ml','-o','test'],d,check=False)
    if p.returncode:
        return [arm,api,edit,'reject','-'],p.stderr
    result=run([d/'test'],d).stdout
    return [arm,api,edit,'ok',result],''


def views():
    for arm in 'AB':
        for api in ['ordinary']+(['local','globalfield'] if arm=='B' else []):
            mode='' if api=='ordinary' else ' @ local'
            typ=VIEW.replace('buf : bytes;', 'buf : bytes @@ global;') if api=='globalfield' else VIEW
            for edit,body in [
                ('scalar','let x = Bytes.get_uint8 v.buf v.offset in saved := (fun () -> x); x'),
                ('cache','saved := (fun () -> Bytes.get_uint8 v.buf v.offset); 0'),
                ('extract','let b = v.buf in saved := (fun () -> Bytes.get_uint8 b 0); 0'),
                ('snapshot','let b = Bytes.copy v.buf in saved := (fun () -> Bytes.get_uint8 b 0); 0')]:
                source=CLIENT.replace('MODE',mode).replace('BODY',body).replace('LOCAL','stack_ ' if mode else '')
                if api=='local' and edit=='scalar':
                    yield trial(arm,api,'library',typ,typ,source)
                    source=('external get : bytes @ local -> int -> int = "%bytes_safe_get"\n'
                            +source.replace('Bytes.get_uint8','get'))
                yield trial(arm,api,edit,typ,typ,source)
        sig="val fold : ('a -> int -> 'a) -> 'a -> bytes -> 'a"
        for edit,callback in [('scalar','fun _ x -> saved := (fun () -> x); x'),
                              ('extract','fun _ x -> Bytes.get_uint8 x 0')]:
            src=CLIENT[:CLIENT.index('let observe')]+'''let () =
  let slot = Bytes.of_string "A" in
  let answer = fold (CALLBACK) 0 slot in
  Bytes.set slot 0 'B';
  Printf.printf "%d %d" answer (!saved ())
'''
            yield trial(arm,'fold',edit,FOLD,sig,src.replace('CALLBACK',callback))


def record(name,tests):
    rows,logs=[],[]
    for r,err in tests:
        print(*r,flush=True)
        rows.append(r)
        if err:
            logs.extend([' '.join(r[:3]),err.rstrip()])
    save(name,'arm api edit outcome before_after',rows)
    (DATA/(name+'.txt')).write_text('\n'.join(logs)+'\n')


if __name__=='__main__':
    record('views',views())
