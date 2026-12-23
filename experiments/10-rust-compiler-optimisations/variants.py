from pathlib import Path

HERE=Path(__file__).resolve().parent


def change(d,variant):
    src=d/'src'
    if variant in ['scalar','lanes','pairs']:
        f=src/'reduction.rs'
        text=f.read_text()
        f.write_text((HERE/(variant+'.rs')).read_text()+'\n'+text[text.index('#[inline]',1):])
    else:
        raise ValueError(variant)
