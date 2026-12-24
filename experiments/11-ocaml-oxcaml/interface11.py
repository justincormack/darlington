"""Generate the interface edit from the tested kernel and window sources."""
from tools11 import HERE
import shutil

RECORD='''let saved_reports = ref ([] : bytes list)
let log (v : Window.tMODE) =
  let n = 1 + v.length * 4 in
  let b = Bytes.create n in
  Bytes.blit v.buf 0 b 0 n;
  saved_reports := b :: !saved_reports

'''
SCALAR='''let log (v : Window.tMODE) = ignore (Sys.opaque_identity v.length)

'''


def edit(d,text,extended,retain):
    m='raw' if extended else 'reductions'
    for ext in ('.mli','.ml'):
        shutil.copy(HERE/(m+ext),d/(m+ext))
    start=text.index('let sum cells')
    body='let sum = Reductions.sum'
    if extended:
        body='''external box : int64_u -> int64 = "%box_int64"
let sum a i len = box (Raw.boundary a i len)'''
    text=text[:start]+body+'\n'+text[text.index('let rows cells',start):]
    mode=' @ local' if extended else ''
    for ext in ('.mli','.ml'):
        p=d/('window'+ext)
        s=p.read_text().replace('bytes -> t','bytes -> (t'+mode+' -> unit) -> t')
        s=s.replace('let update cells marks ','let update cells marks log ')
        s=s.replace('  for j =','  log v;\n  for j =')
        p.write_text(s)
    logger=(RECORD if retain else SCALAR).replace('MODE',mode)
    text=text.replace('let update_packet',logger+'let update_packet')
    text=text.replace('Window.update cells marks (','Window.update cells marks log (')
    if retain:
        text=text.replace('  let frames = receive','  saved_reports := [];\n  let frames = receive')
    return text,m
