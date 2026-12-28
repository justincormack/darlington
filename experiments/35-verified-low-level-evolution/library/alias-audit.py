"""Run a fresh independent alias seed and compare the exact routine slices."""
import sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
from check import extract
from aliases import run
from hashlib import sha256

for i in range(6,10):
    d=Path('bench/build/evolution')/str(i)
    run(d,38920)
    with (d/'worker.so').open('rb') as f:
        elf=ELFFile(f)
        (sym,)=elf.get_section_by_name('.symtab').get_symbol_by_name('add_into')
        (pos,)=elf.address_offsets(sym['st_value'],sym['st_size'])
        f.seek(pos)
        body=f.read(sym['st_size'])
    for shift in ('bench0','bench32'):
        assert extract((d/shift).read_bytes(),'add_into')[1]==body
    print(i,'both links',len(body),sha256(body).hexdigest())
