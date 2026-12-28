"""Recreate the scored executables without changing raw measurements."""
from pathlib import Path
import sys
import json
sys.path.insert(0,'bench')
from reserve import compile_one, digest

for group in ('baseline','search','evolution'):
    data=json.loads(Path('bench',group+'.json').read_text())
    for name,identity in data['harness'].items():
        assert digest(Path('bench')/name)==identity,name
    for i,record in enumerate(data['builds']):
        src=Path('bench')/record['source']
        checked=compile_one(src,Path('bench')/data['out']/str(i))
        checked['source']=record['source']
        assert checked==record,(group,i)
    print(group,len(data['builds'])*2,'links match')
