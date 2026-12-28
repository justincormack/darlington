from pathlib import Path
import sys, json
sys.path.insert(0,'.')
import pilot.loop,repair.loop
exe=Path('build/early/Cbase/aarch64/bench0').read_bytes()
_,start,raw,_=pilot.loop.decode(exe)
assert raw[60:64]==bytes.fromhex('070080d2')
off=exe.index(raw)+60
test=exe[:off]+bytes.fromhex('28786afc')+exe[off+4:]
for tool,mp in [(pilot.loop,'workers/C/base/arm.json'),(repair.loop,'repair/C-arm.json')]:
    print(tool.__name__,tool.decode(test)[3][start+60])
    v=tool.verify(test,json.loads(Path(mp).read_text()))
    print(v['sha256'],len(v['paths']),sum(60 in r['steps'] for r in v['paths']))
