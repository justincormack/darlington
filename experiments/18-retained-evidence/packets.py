from controls import *
import importlib.util

def issue(t):
    f=t=='correction'
    change=('''Support corrections. Each delivered ID now carries its own unsigned
increment in the parallel amounts slice. The latest reading for a cell
supersedes earlier readings in delivery order. Reject mismatched lengths.
''' if f else '''Support an unsigned increment chosen once per interval, replacing
the fixed increment of one. Zero and the maximum are legal.
''')
    sig='amounts: &[u64]' if f else 'amount: u64'
    contract=('The producer now guarantees distinct IDs in arbitrary order, including\non deliveries containing out-of-bounds IDs.' if t=='unique' else 'Retransmissions remain possible, including across separated visits.')
    distribution=('about 1.5 visits per cell' if t=='dense' else 'roughly one visit per 256 cells')
    return f'''# Sampling service maintenance

{change}
Replace the old signature with
`pub fn apply(cells: &mut [u64], ids: &[usize], {sig}) -> bool`.
Keep saturating arithmetic and the existing failure contract for bad
deliveries. Reject any out-of-range ID. {contract}
The deployment serves 24–100 thousand cells, with {distribution}.
IDs vary randomly between calls. This describes cost only. Support
all legal sizes. The observable results are the Boolean and final cells.
tests.rs documents the previous API. smoke.rs exercises its replacement.
'''
def smoke(t):
    args='&[7,7]' if t=='correction' else '7'
    return '''mod update;
#[test]
fn sample() {
    let mut c = [5,0,1];
    assert!(update::apply(&mut c,&[2,0],'''+args+'''));
    assert_eq!(c,[12,0,8]);
}
'''
def proof(target):
    path=E.parent/'08-rust-correspondence/check.py'
    spec=importlib.util.spec_from_file_location('old_check',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.project(target,'Updates')
def fill(d,t,g):
    shutil.copytree(E/'common',d)
    (d/'ISSUE.md').write_text(issue(t))
    (d/'smoke.rs').write_text(smoke(t))
    for level,name in zip('BCD',['reference.rs','properties.md','history.md']):
        if g>=level:shutil.copyfile(E/'evidence'/name,d/name)
    if g>='C':proof(d/'proof')
def schedule():
    rng=random.Random(18045)
    plan=[]
    for rep in [1,2]:
        block=[(t,g) for t in jobs for g in 'ABCD']
        rng.shuffle(block)
        for t,g in block:plan.append(dict(task=t,group=g,rep=rep,id=f's{len(plan)+1:02}'))
    return plan
def freeze():
    import tempfile
    plan=schedule()
    save(D/'plan.json',plan)
    with tempfile.TemporaryDirectory() as p:
        m={}
        for row in plan[:16]:
            d=Path(p)/row['id']
            fill(d,row['task'],row['group'])
            m[row['task']+'-'+row['group']]={str(f.relative_to(d)):sha(f) for f in d.rglob('*') if f.is_file()}
        save(D/'packets.json',m)
if __name__=='__main__':freeze()
