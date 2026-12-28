from loop import *
for isa,changes in {
    'x86':[(0x1b,'4e1314ce','4e0314ce'),(8,'7421','7521'),(0x22,'4e8914cf','4e8914ce'),(0,'4531c9','4831db')],
    'arm':[(0x28,'e70008ba','e70008ab'),(12,'80010054','81010054'),(0x30,'077825f8','277825f8'),(0,'e5031faa','f3031faa')]
}.items():
    name=isa+'-d'
    blob=Path('build/'+name).read_bytes()
    raw=decode(blob)[2]
    assert blob.count(raw)==1
    for label,(offset,old,new) in zip(('drop carry','wrong exit','input store','saved clobber'),changes):
        assert raw[offset:offset+len(old)//2].hex()==old
        mutant=blob.replace(raw,raw[:offset]+bytes.fromhex(new)+raw[offset+len(old)//2:])
        try: verify(mutant,json.loads(Path(name+'.json').read_text()))
        except (AssertionError,ValueError) as e: print(isa,label,hashlib.sha256(mutant).hexdigest(),repr(e)[:140])
        else: raise RuntimeError('false acceptance')
