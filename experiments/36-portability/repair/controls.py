"""Run the unmodified pilot controls with the repair checker, then local mutations."""
import hashlib
import json
import os
import runpy
from pathlib import Path
import loop

# Pilot scripts read relative pilot paths. Import repaired loop first.
cwd = Path.cwd()
assert Path(loop.__file__).resolve() == cwd/'loop.py'
try:
    os.chdir('../pilot')
    for script in ('faults.py','segment_control.py'):
        runpy.run_path(script)
finally:
    os.chdir(cwd)

def fault(label, tag, binary, offset, old, new, want):
    blob=Path('../workers',tag[0],'base',binary).read_bytes()
    raw=loop.decode(blob)[2]
    old,new=bytes.fromhex(old),bytes.fromhex(new)
    assert len(old)==len(new) and raw[offset:offset+len(old)]==old and blob.count(raw)==1
    mutant=blob.replace(raw,raw[:offset]+new+raw[offset+len(old):])
    config=json.loads(Path(tag+'.json').read_text())
    try:
        loop.verify(mutant,config)
    except AssertionError as e:
        assert want in ('frame','restore') and e.args[0][0]==want,repr(e)
        result=want
    except ValueError as e:
        assert want=='SAT' and e.args[0][3]==loop.SOLVER_STATE.SAT,repr(e)
        result='SAT on '+str(e.args[0][:3])
    else:
        raise RuntimeError('false acceptance of '+label)
    print(tag, label, hex(offset), old.hex(), new.hex(), hashlib.sha256(mutant).hexdigest(), result)

x86='build/x86_64/bench0'
arm='build/aarch64/bench0'
fault('different save','A-x86',x86,2,'53','55','frame')
fault('wrong pop','C-x86',x86,0x76,'5d','5b','restore')
# ADD RSP,RAX instead of MOV RSP,RBP. RAX has a zero concrete representative,
# but can be one on nonempty returns. Concrete slot matching alone misses this.
fault('carry alters stack','C-x86',x86,0x73,'4889ec','4801c4','SAT')
fault('missing R14 initialization','A-x86',x86,0x36,'4531f6','4531db','SAT')
fault('drop odd carry','A-x86',x86,0x90,'4883d300','4883c300','SAT')
fault('wrong CINC source','B-arm',arm,0x2c,'a0358d9a','80358c9a','SAT')
fault('wrong CSINC source','B-arm-2','port2/'+arm,0x2c,'a0359f1a','80359f1a','SAT')
fault('wrong UXTB source','C-arm-1','port.bench0.control',0x28,'001c0053','201c0053','SAT')
# Clear R14 before pushing. Replace MIN(n,m) with m under the contract.
# Frame names, slots, instruction lengths downstream and arithmetic still match.
fault('save clobbered R14','A-x86',x86,0,'4156534939c84989c94d0f42c8','4531f64156534d89c190909090','SAT')

# B has unreachable alignment padding before the second cut. Give it
# a copy of that invariant and a lower rank so fall-through checks still hold.
for impossible in (False,True):
    cfg=json.loads(Path('B-x86.json').read_text())
    cfg['72']=dict(cfg['80'],rank=-1)
    if impossible: cfg['72']['facts']=['i<m','i>=m']
    try:
        loop.verify(Path('../workers/B/base',x86).read_bytes(),cfg)
    except AssertionError as e:
        if impossible: assert e.args[0]=='vacuous origin',str(e)
        else: assert e.args[0][0]=='unreachable',str(e)
        print('B-x86 rejected extra cut at +72',str(e))
    else:
        raise RuntimeError('false acceptance of unreachable cut')
