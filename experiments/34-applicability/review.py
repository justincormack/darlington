"""External validation of construction and transfer including fresh Lean processes."""
from rules import *
import subprocess, time, os, tempfile
from replay import timed
from construction.A import solution as automatic
from construction.E import solution as explicit
from construction.D import solution as direct

os.sched_setaffinity(0,{2})
builds=links()
dev=Module('dev')
mods = {n:Module(n) for n in MAIN}
records={}
for arm,method in zip('DEA',[direct,explicit,automatic]):
    p=Path('construction')/arm
    record=records[arm]={}
    for kind in ('Cold','Warm'):
        start=time.perf_counter()
        source=(p/(kind+'.lean')).read_text()
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'Test.lean'
            f.write_text(source+'\n#print axioms room\n')
            out=subprocess.check_output(['lean',f],text=True)
        assert 'sorryAx' not in out
        record[kind]=[time.perf_counter()-start,out]
    result=method.solve('dev',dev.code)
    assert result==load(p/'dev.json') and len(result)==2
    for k,v in result.items():
        dev.generate(k,v,builds)
    def unassisted():
        return {k:w for m in mods.values() for k,w in method.solve(m.name,m.code).items()}
    record['unassisted']=unassisted()
    record['selection_us']=timed(unassisted)
    def validate(changes):
        return [mods[k.split('.')[0]].generate(k,w,builds) for k,w in changes.items()]
    validate(record['unassisted'])
    for path in sorted((p/'use').glob('*.json')):
        changes=load(path)
        validate(changes)
        record[path.name]=[len(changes),timed(lambda:validate(changes))]
    print(arm,len(record['unassisted']),record['Cold'],record['Warm'])
Path('data/review.json').write_text(json.dumps(records,indent=1)+'\n')
