from grid12 import *
import evidence
import events
from variants import change as original


def change(d,v):
    if v!='hint':
        return original(d,v)
    f=d/'src/borrowed.rs'
    src=f.read_text()
    pat='Message::External([first, second]) => {'
    assert src.count(pat)==1
    f.write_text(src.replace(pat,pat+'\n                std::hint::cold_path();'))


def checks():
    evidence.WORK=WORK
    events.change=evidence.change=change
    instrument=events.instrument
    events.instrument=lambda d,v:instrument(d,'base' if v in ('dense','hint') else v)
    d=WORK/'correct'
    reset(d)
    ref=evidence.reference(d)
    rows=[]
    for v in ['base','dense','equal','joined','hint']:
        r=evidence.verify(d,v,ref)
        shutil.rmtree(d/v)
        e=events.observe(d,v,ref)
        rows.append(r+e[1:])
    save('grid-checks','variant tests traces batches lean service observer events accepted rejected errors',rows)


if __name__=='__main__':
    if sys.argv[1]=='checks':
        checks()
    else:
        for label,v in [('C','joined'),('D','joined'),('E','equal'),('G','dense'),('H','hint')]:
            build(label,v)
        sample('development',list('ABCDXEGH'),list(cases(DEV)))
