"""Replay 08 on the old and new interfaces in the same build directories."""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from compile_grid import DATA, HERE, WORK, cargo, install_receiver, output, sha, source

OLD = HERE.parent/'08-rust-correspondence'
sys.path.insert(0,str(OLD))
import check
import compare as oracle


def extra():
    f = oracle.fragment
    # Slots 0 and 1 are overwritten with completely different, shorter packets.
    yield 'before',1,[f(0,[2,3]),f(0,[4]),f(5),f(4),f(3),f(2),
                      f(1),f(1,[7]),f(2),f(3),f(4),f(5)]
    yield 'cross duplicate',1,oracle.pair([2,3,4,5],[2,8])
    yield 'short refill',1,oracle.pair([2,3,4,5,6,7],[])
    yield 'late pair',1,oracle.pair([],[3,4,4,7])
    yield 'late fault',1,oracle.pair([2],[3])[:-1]+[bytes([1,7])]


def artifacts(lean,crate):
    files = list((lean/'.lake/build/lib/lean').rglob('*.olean'))
    files += [lean/'.lake/build/bin/oracle']
    files += [crate/'target/release'/x for x in ['observe','activity-grid']]
    return {f.name:[sha(f),f.stat().st_mtime_ns] for f in files if f.exists()}


def replay(path):
    lean,crate = path/'lean',path/'crate'
    check.project(lean,'oracle')
    source(crate,'a','all')
    (crate/'src/bin').mkdir()
    cases = list(oracle.cases())
    lean_input,rust_input = oracle.inputs(path,cases)
    old = json.loads((OLD/'data/comparison.json').read_text())
    assert sha(lean_input)==old['lean_input'] and sha(rust_input)==old['rust_input']
    with lean_input.open('a') as a,rust_input.open('a') as b:
        for name,w,packets in extra():
            print(json.dumps(dict(width=w,packets=list(map(list,packets)))),file=a)
            print(w,*(p.hex() or '-' for p in packets),file=b)
    cases.extend(extra())
    original = (OLD/'observe.rs').read_text()
    obs = crate/'src/bin/observe.rs'
    obs.write_text(original)
    times = {}
    def record(label,cmd,cwd,**opts):
        times[label],log = check.timed(cmd,cwd,**opts)
        return log
    rx = crate/'src/receiver.rs'
    report = dict(cases=len(cases),timings_ns=times)
    for stage in ['resident','recycled','fault']:
        if stage=='recycled':
            install_receiver(crate)
            obs.write_text(oracle.replace_once(original,'let frames = match G::decode(packets)',
                'let mut rx = activity_grid::receiver::Receiver::default();\n    let frames = match rx.read::<G>(packets)'))
        if stage=='fault':
            rx.write_text(oracle.replace_once(rx.read_text(),
                'first.clone_from_slice(slots);\n        feed.fill(slots);',
                'feed.fill(slots);\n        first.clone_from_slice(slots);'))
        cmd = cargo('release',stage='a' if stage=='resident' else 'b')
        log = record(stage+'-rust',cmd+['--bin','observe'],crate)
        report[stage] = dict(rustc_calls=log.count(' --crate-name activity_grid ')+log.count(' --crate-name observe '))
        exe = crate/'target/release/observe'
        raw = record(stage+'-observe',[exe],crate,input=rust_input.read_text())
        actual = [json.loads(s) for s in raw.splitlines()]
        if stage=='fault':
            failures = [name for (name,_,_),x,y in zip(cases,actual,baseline,strict=True) if x!=y]
            assert 'before' in failures and 'short refill' in failures
            report[stage].update(differences=len(failures),extra_failures=[name for name,_,_ in extra() if name in failures],binary=sha(exe))
            break
        record(stage+'-lake',['lake','build','oracle'],lean)
        ref = record(stage+'-oracle',[lean/'.lake/build/bin/oracle',lean_input],lean)
        expected = [json.loads(s) for s in ref.splitlines()]
        start = time.perf_counter_ns()
        _,errors,_ = oracle.assess(cases[:7500],expected[:7500],actual[:7500],'clean')
        assert errors==old['diagnostics']
        for (name,_,_),r,variants in zip(cases[7500:],expected[7500:],actual[7500:],strict=True):
            if name=='late fault':
                assert r is None and all(isinstance(x,str) for x in variants)
            else:
                assert r is not None and all(x==r for x in variants)
        if stage=='resident':
            baseline = actual
        else:
            assert actual==baseline
        times[stage+'-compare'] = time.perf_counter_ns()-start
        oracle.CARGO = cmd
        traces,service = oracle.full_service(crate)
        assert traces==136
        report[stage].update(traces=traces,service=service,adapter=sha(obs),files=artifacts(lean,crate))
        # Record the archive actually linked by the observer, independent of stale targets.
        linked, = [s.split('activity_grid=')[-1].split(' ')[0].rstrip('`')
                   for s in log.splitlines() if ' --crate-name observe ' in s]
        lib = Path(linked)
        members = [s for s in output('ar','t',lib).splitlines() if s.endswith('.o')]
        obj = path/'unit.o'
        objects = {}
        for name in members:
            obj.write_bytes(subprocess.check_output(['ar','p',lib,name]))
            objects[name] = sha(obj)
        report[stage]['rlib'] = dict(name=lib.name,sha=sha(lib),objects=objects)
        if stage=='recycled':
            for name,value in report['resident']['files'].items():
                if name.endswith('.olean') or name=='oracle':
                    assert report[stage]['files'][name]==value
    bad = subprocess.run(['rustc','--edition=2024',HERE/'conflict.rs'],cwd=crate,
                         text=True,capture_output=True)
    assert bad.returncode and 'E0502' in bad.stderr
    report['lifetime'] = bad.stderr.splitlines()[0]
    (DATA/'replay.json').write_text(json.dumps(report,indent=2)+'\n')
    print(times,report['fault'],report['lifetime'])


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        replay(Path(tmp))
