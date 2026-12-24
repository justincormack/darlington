"""Build a normal service and a separate instrumented copy for the wire checks."""
from tools11 import HERE, WORK, DATA, compiler, run, sha, save
from pathlib import Path
import hashlib
import shutil
import sys
import time

BASE = [(arm,store) for arm in 'AB' for store in ('boxed','packed')]


def events(text, fault, view=False):
    for mark,body in [('VALIDATE','Printf.eprintf "v%d " i;'),
                      ('VISIT','Printf.eprintf "u%d " i;'),
                      ('WRITE','Printf.eprintf "w%d " i;'),
                      ('INTERVAL','prerr_endline ".";')]:
        tag='(* '+mark+' *)'
        if view and mark in ("VALIDATE","INTERVAL"):
            continue
        assert text.count(tag)==1
        text=text.replace(tag,body)
    if fault:
        ab='update_packet cells marks a;\n          update_packet cells marks b'
        assert text.count(ab)==1
        text=text.replace(ab,ab.replace('marks a','marks tmp').replace('marks b','marks a').replace('marks tmp','marks b'))
    return text


def view_source(d,text,local,mode):
    ml=(HERE/'window.ml').read_text()
    mli=(HERE/'window.mli').read_text()
    if local:
        ml=ml.replace('get32 : bytes ->','get32 : bytes @ local ->')
        ml=ml.replace('marks v =','marks (v : t @ local) =')
        mli=mli.replace('-> t ->','-> t @ local ->')
    if mode=='events':
        ml=events(ml,False,True)
    (d/'window.ml').write_text(ml)
    (d/'window.mli').write_text(mli)
    allocate='stack_ ' if local else ''
    call='  Window.update cells marks ('+allocate+'{buf=p.data; offset=1; length=count p}); ()'
    start=text.index('  for j = 0 to count p')
    return text[:start]+call+text[text.index('\nlet apply',start):]


def build(arm,store,mode='normal'):
    label=arm+'-'+store+'-'+mode
    d=WORK/label
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    text=(HERE/'grid.ml').read_text()
    if mode in ('events','swap'):
        text=events(text,mode=='swap')
    modules=[]
    if store in ("copy","reuse","consume"):
        from policies import policy
        text=policy(text,store,arm=="C3")
        store="packed"
    if store in ('edit','retain'):
        from interface11 import edit
        extended=arm=='C3'
        text=view_source(d,text,extended,mode)
        text,m=edit(d,text,extended,store=='retain')
        modules.extend(['window',m])
        store='packed'
    if store in ('view','local'):
        text=view_source(d,text,store=='local',mode)
        store='packed'
        modules.append('window')
    if mode=="snapshots":
        text=text.replace("Observer.sample previous i, ok",
            "prerr_endline (vector (8*w) (fun j -> word (Observer.sample previous j)));\n        Observer.sample previous i, ok")
    (d/'grid.ml').write_text(text)
    for src,dst in [(store,'cells'),('observer','observer'),('driver','driver')]:
        shutil.copy(HERE/(src+'.ml'),d/(dst+'.ml'))
    cmd=compiler("B" if arm in ("B3","C3") else arm) + (["-O3"] if arm.endswith("3") else [])
    start=time.monotonic_ns()
    run(cmd+['-c','cells.ml'],d)
    run(cmd+['-opaque','-c','observer.ml'],d)
    for m in modules:
        run(cmd+['-opaque','-c',m+'.mli',m+'.ml'],d)
    link=['-I','+unix','unix.cmxa','cells.cmx','observer.cmx',*[m+'.cmx' for m in modules],'grid.ml','driver.ml','-o','grid']
    run(cmd+link,d)
    elapsed=time.monotonic_ns()-start
    exe=d/'grid'
    digest=hashlib.sha256(b''.join(p.read_bytes() for p in sorted(d.glob('*.ml*')))).hexdigest()
    row=[label,digest,sha(exe),elapsed]
    if mode=='normal':
        (d/'asm').write_text(run(['objdump','-d','--no-show-raw-insn',exe]).stdout)
        ir=run(cmd+['-dcmm','-S',*link[:-1],'inspect'],d,check=True)
        (d/'grid.cmm').write_text(ir.stderr)
        row.append(sha(d/'inspect'))
    else:
        row.append('-')
    return row


if __name__=='__main__':
    pairs=[('dev','packed'),('dev','boxed')] if 'dev' in sys.argv else BASE
    rows=[build(a,s,m) for a,s in pairs for m in ['normal','events']]
    rows.append(build(pairs[-1][0],'packed','swap'))
    if 'dev' not in sys.argv:
        save('service-build','label source binary wall_ns inspect',rows)
