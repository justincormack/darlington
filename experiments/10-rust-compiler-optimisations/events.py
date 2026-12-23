"""Instrument interval consumption separately from decoded observation and timings."""
from evidence import reference, grid, change, check, oracle, OLD, WORK, bench, sha, args
from pathlib import Path
import tempfile
import json
import sys

TRACE="""
thread_local! {
    static LOG: std::cell::RefCell<Vec<[usize; 2]>> = const { std::cell::RefCell::new(Vec::new()) };
}
pub fn event(kind: usize, i: usize) {
    LOG.with_borrow_mut(|log| log.push([kind,i]));
}
pub fn take() -> Vec<[usize; 2]> {
    LOG.with_borrow_mut(std::mem::take)
}
"""


def instrument(d,v):
    f=d/'src/borrowed.rs'
    text=f.read_text()
    once=oracle.replace_once
    if v in ['base','baseEdit']:
        text=once(text,'|i| i < self.0.len()', '|i| { event(0,i); i < self.0.len() }')
        g=d/'src/idiomatic.rs'
        orig=g.read_text()
        orig=once(orig,'for i in ids {','for i in ids { crate::borrowed::event(1,i);')
        g.write_text(once(orig,'seen[i] = true;', 'crate::borrowed::event(2,i); seen[i] = true;'))
    else:
        if v=='swap':
            text=once(text,'visit(first);\n    visit(second);','visit(second);\n    visit(first);')
        if v=='visit':
            text=once(text,'|i| i < cells.len()', '|i| { event(0,i); i < cells.len() }')
        else:
            text=once(text,'i < cells.len()\n', 'event(0,i); i < cells.len()\n')
        text=once(text,'if !seen[i] {','event(1,i); if !seen[i] {')
        text=once(text,'seen[i] = true;', 'event(2,i); seen[i] = true;')
    if v in ['checked','assume']:
        text=once(text,'use super::Words;', 'use super::{event, Words};')
        text=text.replace('debug_assert!(i < cells.len());','assert!(i < cells.len());')
    f.write_text(text+TRACE)


def observe(path,v,ref):
    cases,inputs,expected,_,_=ref
    d=path/v
    grid.source(d,'b','all')
    if v!='base':
        change(d,'split' if v=='swap' else v)
    instrument(d,v)
    obs=(OLD/'observe.rs').read_text()
    obs=obs.replace('G::decode(packets)','rx.read::<G>(packets)').replace(
        'let frames =','let mut rx = activity_grid::receiver::Receiver::default(); let frames =')
    obs=obs.replace('let ok = grid.apply(w, msg);','''let ok = grid.apply(w, msg);
        println!("{:?}", activity_grid::borrowed::take());''')
    obs=obs[:obs.index('        println!(\n            "[{},{},{}]"')]+'''        println!("{}", observe::<Borrowed>(w, &packets, borrowed));
    }
}
'''
    (d/'src/bin').mkdir()
    (d/'src/bin/observe.rs').write_text(obs)
    check.timed(args('release')+['--bin','observe'],d)
    exe=d/'target/release/observe'
    lines=iter(check.timed([exe],d,input=inputs)[1].splitlines())
    errors=accepted=rejected=0
    for (_,w,_),case in zip(cases,expected,strict=True):
        if case is None:
            assert isinstance(json.loads(next(lines)),str)
            continue
        for ids,(ok,_) in zip(*case,strict=True):
            actual=json.loads(next(lines))
            events=[]
            if isinstance(ids,list):
                for i in ids:
                    events.append([0,i])
                    if i>=8*w:
                        break
                if ok:
                    accepted+=1
                    seen=set()
                    for i in ids:
                        events.append([1,i])
                        if i not in seen:
                            events.append([2,i])
                            seen.add(i)
                else:
                    rejected+=1
            errors+=events!=actual
        assert json.loads(next(lines))==case
    assert next(lines,None) is None and (errors>0)==(v=='swap')
    print(v,accepted,rejected,errors,flush=True)
    return [v,sha(exe),accepted,rejected,errors]


if __name__=='__main__':
    stage=sys.argv[1]
    names={'edit':['joined','splitEdit','equalEdit','joinedEdit','baseEdit'],'bounds':['checked','assume'],'equal':['equal'],'split':['base','visit','split','swap']}[stage]
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        path=Path(tmp)
        ref=reference(path)
        rows=[observe(path,v,ref) for v in names]
    bench.run.save(stage+'-events','variant binary accepted rejected differences',rows)
