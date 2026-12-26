"""Compile the common mathematical result with the actual used rows."""
from study import *
import re

def build():
    sys.path.insert(0,str(P))
    import bridge
    from kit import decode
    H=read(ROOT/'roles/roles.json')
    manifest=read(ROOT/'cases/manifest.json')
    checks,rows={},{}
    for key,h in H.items():
        path=W/'links'/key
        assert sha(path.read_bytes())==h['binary']
        width=manifest[key.split('.')[0]]['width']
        data=decode(path)[1](h['table'],128*width)
        name='r'+sha(data)
        rows[key]=dict(binary=h['binary'],table=h['table'],bytes=width,data=name)
        checks[name]=dict(obj=dict(binary=h['binary'],base=h['table'],data=data.hex()),
                          cert=dict(base=h['table'],stores=[dict(width=width)]))
    definitions=P.parent/'proofs/models'
    spec=(definitions/'Spec.lean').read_text()
    src=bridge.generate(checks)
    assert src.startswith(spec)
    impl=(ROOT/'Iteration.lean').read_text().replace('-- INSERT',src[len(spec):])
    for name in sorted(checks):
        impl+=f'''
theorem checked_{name} {{n seen out c s e k}}
    (g : Iteration30.Groups linked_{name} n seen out c s e k) :
    out = seen.filter oddWord ∧ c = out.length ∧ s = total out ∧
    e ≤ n ∧ k % 4 = 0 := Iteration30.iteration linked_{name}_valid g
#print axioms checked_{name}
'''
    d=W/'lean'
    d.mkdir(exist_ok=True,parents=True)
    (d/'Spec.lean').write_text(spec+'\n'+(definitions/'Changes.lean').read_text())
    shutil.copy(ROOT.parent/'27-representation-optimisation/Models27.lean',d)
    shutil.copy(definitions/'Bridge.lean',d)
    (d/'Iteration.lean').write_text(impl)
    record={}
    for module in ['Models27','Spec','Bridge','Iteration']:
        f=module+'.lean'
        t=time.monotonic()
        p=subprocess.run(['lean','-j1','-o',module+'.olean',f],cwd=d,
             env=dict(os.environ,LEAN_PATH='.'),text=True,capture_output=True)
        out=p.stdout
        assert p.returncode==0,(out,p.stderr)
        record[f]=dict(sha=sha((d/f).read_bytes()),stdout=out,wall=time.monotonic()-t)
    reports=re.findall(r'depends on axioms: \[(.*?)\]'," ".join(out.split()))
    assert len(reports)==2+2*len(checks) and all(
       set(r.split(', '))<={'propext','Classical.choice','Quot.sound'} for r in reports)
    return dict(inputs=record,bindings=rows)

if __name__=='__main__':
    f=D/'tables.json.gz'
    new=build()
    if 'write' in sys.argv:
        write(f,new)
    old=read(f)
    for item in new['inputs'].values(): del item['wall']
    for item in old['inputs'].values(): del item['wall']
    assert new==old
    print(len(new['bindings']),'bindings',len(set(r['data'] for r in new['bindings'].values())),'tables')
