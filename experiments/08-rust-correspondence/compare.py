"""Compare the executable Lean contract with three real grid implementations."""
from collections import Counter
import csv
import itertools
import json
from pathlib import Path
import platform
import time
import shutil
import subprocess
import tempfile

from check import DATA, HERE, WORK, project, sha, timed

GRID = HERE.parent/'06-rust-grid'
ORIGINAL = [json.loads(s) for s in (GRID/'cases.jsonl').read_text().splitlines()]
CARGO = ['cargo','build','--locked','--offline','--release','--features','selection']
NAMES = ['native','idiomatic','borrowed']


def fragment(tag, ids=()):
    return bytes([tag])+b''.join(i.to_bytes(4,'little') for i in ids)


def pair(left, right):
    empty = [fragment(t) for t in range(1,6)]
    return [fragment(0,left),*empty,fragment(0,right),*reversed(empty)]


def cases():
    for i,c in enumerate(ORIGINAL):
        yield f'06-{i}', c['w'], list(map(bytes.fromhex,c['wire']))
    for n in range(5):
        for ids in itertools.product([0,1,2,7,8,0xffffffff],repeat=n):
            for split in range(n+1):
                yield 'bounded',1,pair(ids[:split],ids[split:])
    yield 'asymmetric',1,pair([0x01020304,0xff008001],[256,65536])
    yield 'interleaved',1,[fragment(t,[i%8]) for i,t in enumerate([5,4,5,0,2,4,1,3,0,2,3,1])]
    yield 'recovery',1,[fragment(0,[2,2]),fragment(1,[2]),fragment(0,[8]),
                        fragment(1,[2]),*[fragment(t) for t in [2,3,4,5]*2]]
    yield 'saturation',1,pair([0,1,7],[7,1,0])
    yield 'strides',1,[bytes([s]) for s in [0,255,1,2,3,0]]
    yield from malformed()


def malformed():
    good = pair([],[])
    yield 'no frames',1,[]
    yield 'too few',1,good[:-1]
    yield 'too many',1,good+[fragment(0)]
    yield 'short scan',1,[b'']+[b'\0']*5
    yield 'long scan',1,[b'\0\0']+[b'\0']*5
    yield 'empty fragment',1,[b'',*good[1:]]
    for n in [1,2,3]:
        yield f'tail {n}',1,[bytes(1+n),*good[1:]]
    yield 'invalid tag',1,[fragment(6),*good[1:]]
    yield 'overfilled',1,[fragment(1),*good[1:]]
    yield 'count then empty',1,[fragment(0)]*3+[b'']+good[4:]
    yield 'count then tail',1,[fragment(0)]*3+[bytes(2)]+good[4:]


def inputs(path, corpus):
    assert len(ORIGINAL)==17 and len(corpus)==7500
    assert sum(name=='bounded' for name,_,_ in corpus)==7465
    lean = path/'cases.jsonl'
    rust = path/'cases.hex'
    with lean.open('w') as a, rust.open('w') as b:
        for _,w,packets in corpus:
            assert 1<=w<=65536
            print(json.dumps(dict(width=w,packets=list(map(list,packets)))),file=a)
            print(w,*(p.hex() or '-' for p in packets),file=b)
    return lean,rust


def full_service(path):
    # Preserve all prior observations, including summaries, checkpoints and archives.
    timed(CARGO+['--bin','activity-grid'],path)
    exe = path/'target/release/activity-grid'
    count = 0
    for c in ORIGINAL:
        for source in ['direct','checkpoint']:
            for v in NAMES+['reused']:
                cmd = [exe,v,source,c['caller'],str(c['w']),str(c['q']),str(c['left']),'test']
                out = subprocess.check_output(cmd,input='\n'.join(c['wire'])+'\n',
                                              text=True,stderr=subprocess.PIPE)
                rows = [json.loads(s) for s in out.splitlines()]
                assert [rows[:6],*rows[6:]]==c['expected']
                count += 1
    return count,sha(exe)


def replace_once(text,old,new):
    assert text.count(old)==1, old
    return text.replace(old,new)


def revisions(base):
    edit = replace_once(base,'.map(|&x| u32::from_le_bytes(x) as usize)',
                        '.copied().map(u32::from_le_bytes).map(|x| x as usize)')
    for version,source in [('original',base),('edited',edit)]:
        yield version,'clean',source
        yield version,'swap',replace_once(source,'[first, second]: [Words','[second, first]: [Words')
        # Deliberately faulty validation. Stop at the first duplicate and commit
        # just the valid prefix, potentially overlooking an invalid suffix.
        yield version,'truncate',replace_once(source,
            '''if !ids.clone().all(|i| i < self.0.len()) {
                    return false;
                }''',
            '''let mut seen = vec![false; self.0.len()];
                let mut count = 0;
                for i in ids.clone() {
                    if i >= seen.len() { return false; }
                    if seen[i] { break; }
                    seen[i] = true;
                    count += 1;
                }
                let ids = ids.take(count);''')


def assess(corpus,expected,observations,fault):
    counts = Counter()
    diagnostics = {}
    witness = None
    for (name,w,packets),ref,actual in zip(corpus,expected,observations,strict=True):
        native,owned,borrowed = actual
        if ref is None:
            assert all(isinstance(e,str) for e in actual) and name!='bounded'
            diagnostics[name] = dict(zip(NAMES,actual))
            continue
        assert native==owned==ref and not isinstance(borrowed,str),name
        if name.startswith('06-'):
            old = ORIGINAL[int(name[3:])]['expected'][0]
            assert ref[1]==[[s[0],s[2]] for s in old]
        order = ref[0]!=borrowed[0]
        decisions = sum(a[0]!=b[0] for a,b in zip(ref[1],borrowed[1],strict=True))
        counts['changed_decisions'] += decisions
        acceptance = decisions>0
        cells = [x[1] for x in ref[1]]!=[x[1] for x in borrowed[1]]
        counts['order'] += order
        counts['acceptance'] += acceptance
        counts['cells'] += cells
        counts['any'] += ref!=borrowed
        if name=='bounded' and witness is None and (order or acceptance):
            witness = dict(width=w,wire=[p.hex() for p in packets],
                           expected=[ref[0][0],ref[1][0]],actual=[borrowed[0][0],borrowed[1][0]])
    assert set(diagnostics)=={name for name,_,_ in malformed()}
    if fault=='clean':
        assert not counts['any'],counts
    elif fault=='swap':
        assert counts['order']>0 and not counts['cells'] and not counts['acceptance']
    else:
        assert counts['acceptance']>0 and counts['cells']>0 and not counts['order']
    return dict(counts),diagnostics,witness


def run(path,corpus):
    lean_input,rust_input = inputs(path,corpus)
    lean = path/'lean'
    project(lean,'oracle')
    timed(['lake','build','oracle'],lean)
    oracle = lean/'.lake/build/bin/oracle'
    crate = path/'rust'
    crate.mkdir()
    for name in ['Cargo.toml','Cargo.lock','rust-toolchain.toml']:
        shutil.copy(GRID/name,crate)
    shutil.copytree(GRID/'src',crate/'src')
    (crate/'src/bin').mkdir()
    shutil.copy(HERE/'observe.rs',crate/'src/bin')
    module = crate/'src/borrowed.rs'
    exe = crate/'target/release/observe'
    result = dict(host=platform.platform(),cpu=next(line.split(':')[1].strip()
                      for line in Path('/proc/cpuinfo').read_text().splitlines()
                      if line.startswith('model name')),
                  cases=len(corpus), bounded=7465, oracle=sha(oracle),
                  lean_input=sha(lean_input), rust_input=sha(rust_input),
                  python=platform.python_version(), rustc=timed(['rustc','-vV'],crate)[1],
                  cargo=timed(['cargo','-V'],crate)[1].strip(),
                  build=CARGO+['--bin','observe'], runs={})
    times = []
    def record(label,cmd,cwd,**kwargs):
        ns,out = timed(cmd,cwd,**kwargs)
        times.append([label,ns])
        return out

    result['sources'] = {str(f.relative_to(crate)):sha(f) for f in sorted(crate.rglob('*'))
                         if f.is_file() and 'target' not in f.relative_to(crate).parts}
    lean_output = record('lean-run',[oracle,lean_input],lean)
    start = time.perf_counter_ns()
    expected = [json.loads(s) for s in lean_output.splitlines()]
    times.append(['lean-parse',time.perf_counter_ns()-start])
    assert len(expected)==len(corpus)
    result['invalid_intervals'] = sum(not ok for x in expected if x for ok,_ in x[1])
    result['rejected_batches'] = sum(x is None for x in expected)
    # Measure the equivalent edit immediately after the original, before any mutants.
    versions = sorted(revisions(module.read_text()), key=lambda v:v[1]!='clean')
    for version,fault,src in versions:
        label = version+'-'+fault
        module.write_text(src)
        record(label+'-build',result['build'],crate)
        if fault=='clean':
            record(label+'-cached',result['build'],crate)
            count,service = full_service(crate)
            assert count==136
        if label=='edited-clean':
            record('lean-after-edit',['lake','build','oracle'],lean)
            assert sha(oracle)==result['oracle']
        raw = record(label+'-run',[exe],crate,input=rust_input.read_text())
        start = time.perf_counter_ns()
        counts,errors,witness = assess(corpus,expected,map(json.loads,raw.splitlines()),fault)
        times.append([label+'-compare',time.perf_counter_ns()-start])
        assert errors==result.setdefault('diagnostics',errors)
        row = dict(module=sha(module),binary=sha(exe),differences=counts)
        if fault=='clean':
            row.update(service=service,full_traces=count)
        else:
            assert witness
            row['first_bounded_witness'] = witness
        result['runs'][label] = row
        print(label,counts,flush=True)
    (DATA/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    with (DATA/'comparison.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['action','wall_ns'])
        out.writerows(times)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    WORK.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        run(Path(tmp),list(cases()))
