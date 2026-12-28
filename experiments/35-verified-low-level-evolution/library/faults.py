"""Fresh identities, same-sized instruction mutations. Use the assembly baseline."""
from check import extract,verify
from pathlib import Path
import hashlib, sys
original=Path(sys.argv[1]).read_bytes()
for name,old,new in [('poly','490fafd0','490fafd1'), ('poly','48135728','48035728'),
                     ('client','7765','7265'), ('client','0f114500','0f114508')]:
    start,body=extract(original,name)
    assert original.count(body)==1 and bytes.fromhex(old) in body
    mutant=original.replace(body,body.replace(bytes.fromhex(old),bytes.fromhex(new),1))
    try:
        verify(mutant,name)
    except (AssertionError,ValueError) as e:
        print(name,old,new,hashlib.sha256(mutant).hexdigest(),repr(e)[:85])
    else:
        raise RuntimeError("accepted mutation "+old)
