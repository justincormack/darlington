"""Audit the exact reserve links with the common post-trial checker."""
import hashlib
import io
import json
import sys
import time
from pathlib import Path
from elftools.elf.elffile import ELFFile
from check import extract, verify

def sha(data):
    return hashlib.sha256(data).hexdigest()

def audit(group):
    run=json.loads(Path('bench',group+'.json').read_text())
    for idx,build in enumerate(run['builds']):
        src=Path('bench')/build['source']
        assert sha(src.read_bytes())==build['sha256']
        base=Path('bench')/run['out']/str(idx)
        assert sha((base/'worker.o').read_bytes())==build['obj']
        names=['vlen','vcmp','vadd','vsub','vmul','poly','client']
        if src.stem in ('layout','madd','alias'): names.append('vmadd')
        if src.stem=='alias': names.append('add_into')
        for shift in ('bench0','bench32'):
            blob=(base/shift).read_bytes()
            assert sha(blob)==build[shift]['sha256']
            for name in names:
                addr,text=extract(blob,name)
                if name!='add_into':
                    assert [addr,len(text)]==build[shift]['symbols'][name]
                t=time.monotonic()
                try:
                    paths=verify(blob,name)
                    if name=='add_into':
                        paths.update({'alias'+k:v for k,v in verify(blob,name,alias=True).items()})
                    verdict='ok'
                except Exception as e:
                    paths={}
                    verdict=repr(e)
                print(json.dumps([idx,shift,name,hex(addr),len(text),sha(text),paths,
                                  verdict,round(time.monotonic()-t,4)]),flush=True)

if __name__=='__main__':
    audit(sys.argv[1])
