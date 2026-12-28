"""Regression from pre-registration review, old hash at 262ca2c."""
from loop import *
blob=Path('build/x86-d').read_bytes()
old,new=map(bytes.fromhex,('480fbae0004e1314ce','0fbae000644e1314ce'))
assert blob.count(old)==1
mutant=blob.replace(old,new)
print(hashlib.sha256(mutant).hexdigest())
try:
    verify(mutant,json.loads(Path('x86-d.json').read_text()))
except ValueError as e:
    print('refused',e)
else:
    print('accepted FS override')
    sys.exit(1)
