"""Reuse the 08 oracle and 09 recycled observer in private builds."""
from matrix import HERE, WORK, DATA, grid, args, sha, json, sys, bench, re
from variants import change
from prepare import stages
from replay import extra, oracle, check, OLD
from pathlib import Path
import tempfile


def reference(path):
    lean=WORK/'lean'
    if not lean.exists():
        check.project(lean,'oracle')
    check.timed(['lake','build','oracle'],lean)
    cases=list(oracle.cases())
    a,b=oracle.inputs(path,cases)
    old=json.loads((OLD/'data/comparison.json').read_text())
    assert sha(a)==old['lean_input'] and sha(b)==old['rust_input']
    with a.open('a') as f,b.open('a') as g:
        for name,w,packets in extra():
            print(json.dumps(dict(width=w,packets=list(map(list,packets)))),file=f)
            print(w,*(p.hex() or '-' for p in packets),file=g)
    cases.extend(extra())
    exe=lean/'.lake/build/bin/oracle'
    raw=check.timed([exe,a],lean)[1]
    return cases,b.read_text(),[json.loads(s) for s in raw.splitlines()],old['diagnostics'],sha(exe)


def verify(path,v,ref):
    cases,inputs,expected,diagnostics,lean=ref
    d=path/v
    grid.source(d,'b','all')
    if v!='base':
        change(d,v)
    (d/'tests').mkdir()
    (d/'tests/edges.rs').write_text((HERE/'edges.rs').read_text())
    cmd=args('release')
    tests=check.timed(['cargo','test',*cmd[3:]],d)[1]
    count=sum(map(int,re.findall('test result: ok. (\\d+) passed',tests)))
    assert count>1
    oracle.CARGO=cmd
    traces,service=oracle.full_service(d)
    assert traces==136
    text=oracle.replace_once((OLD/'observe.rs').read_text(),'let frames = match G::decode(packets)',
        'let mut rx = activity_grid::receiver::Receiver::default();\n    let frames = match rx.read::<G>(packets)')
    (d/'src/bin').mkdir()
    (d/'src/bin/observe.rs').write_text(text)
    check.timed(cmd+['--bin','observe'],d)
    exe=d/'target/release/observe'
    raw=check.timed([exe],d,input=inputs)[1]
    actual=[json.loads(s) for s in raw.splitlines()]
    _,errors,_=oracle.assess(cases[:7500],expected[:7500],actual[:7500],'clean')
    assert errors==diagnostics
    for (name,_,_),r,x in zip(cases[7500:],expected[7500:],actual[7500:],strict=True):
        if name=='late fault':
            assert r is None and all(isinstance(e,str) for e in x)
        else:
            assert r is not None and all(e==r for e in x)
    print(v,count,traces,len(actual),flush=True)
    return [v,count,traces,len(actual),lean,service,sha(exe)]


if __name__=='__main__':
    stage=sys.argv[1]
    names=['base','scalar','lanes','pairs'] if stage=='sum' else [v for v,_ in stages[stage]]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)
        ref=reference(path)
        rows=[verify(path,v,ref) for v in names]
    bench.run.save(stage+'-tests','variant tests traces batches lean service observer',rows)
