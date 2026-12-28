"""Summarize checked links without counting infeasible branch choices as coverage."""
from pathlib import Path
import json
import sys
import loop

directory=Path(sys.argv[1])
print('tag\tbytes\tpaths\tfeasible\tseconds\tdead_offsets\tinfeasible_origin_bits')
for line in Path(sys.argv[2]).read_text().splitlines():
    tag,binary,config=line.split()
    blob=Path(binary).read_bytes()
    arm,start,raw,code=loop.decode(blob)
    proof=json.loads((directory/(tag+'.evidence')).read_text())
    assert proof['sha256']==loop.hashlib.sha256(blob).hexdigest()
    assert proof['bytes']==raw.hex() and proof['map']==json.loads(Path(config).read_text())
    paths=proof['paths']
    active=[p for p in paths if p['feasible']]
    seen={start+pc for p in active for pc in p['steps']}
    dead=sorted(set(code)-seen)
    assert all(code[pc].mnemonic=='nop' for pc in dead),dead
    impossible=[str(p['origin'])+'/'+p['branches'] for p in paths if not p['feasible']]
    print(tag,len(raw),len(paths),len(active),round(proof['seconds'],4),
          ','.join(hex(pc-start) for pc in dead) or '-',','.join(impossible) or '-',sep='\t')
