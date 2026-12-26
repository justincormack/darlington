import json
import sys
from pathlib import Path
sys.path.insert(0,"..")
from solution import solve,candidates
result={}
for name in ['east','north','south','west']:
    module=json.loads(Path(f'../../../corpus/{name}.json').read_text())
    accepted=solve(name,module)
    print(name, len(accepted), len(dict(candidates(name,module))))
    result.update(accepted)
with open(sys.argv[1],"x") as f:print(json.dumps(result,indent=2),file=f)
