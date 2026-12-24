from pathlib import Path
import hashlib, os, json, time, random, shutil, subprocess as sp, tempfile
E=Path(__file__).resolve().parent
D=E/'data'
M=E/'material'
W=Path(os.getenv('W',E.parents[1]/'.lake/rust19')).resolve()
W.mkdir(parents=True,exist_ok=True)
def save(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=1,sort_keys=True)+'\n')
def load(f):return json.loads(f.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(f):return digest(f.read_bytes())
def files(d):return {str(f.relative_to(d)):sha(f) for f in d.rglob('*') if f.is_file()}
def calibration(d,t):
    (d/'ISSUE.md').write_text("""Finish adopting the replacement batch producer in producer.rs.
It now returns an iterator of blocks instead of one block. Use it
in service.rs. Only service.rs ships. The prior producer returned
one sorted set of cell positions. Keep the fork aligned with the
behaviour of reference.rs on every input. Preserve useful local
optimisations. Avoid unrelated changes. The harness builds the
module with producer.rs and service.rs as siblings.
""")
    (d/'service.rs').write_text("""pub fn run(cells: &mut [u64], input: &[usize]) {
    let block = crate::producer::batch(cells.len(), input);
    for i in block {
        cells[i] = cells[i].saturating_add(1);
    }
}
""")
    (d/'reference.rs').write_text("""pub fn run(cells: &mut [u64], input: &[usize]) {
    let start = cells.to_vec();
    for i in crate::producer::batch(cells.len(), input).flatten() {
        cells[i] = start[i].saturating_add(1);
    }
}
""")
    prefix="""use std::collections::BTreeSet;
pub fn batch(n: usize, input: &[usize]) -> impl Iterator<Item=BTreeSet<usize>> + '_ {
"""
    body="""    input.chunks(4).map(move |chunk| {
        chunk.iter().copied().filter(|&i| i < n).collect()
    })
""" if t=='chunks' else """    (0..2).map(move |part| {
        input.iter().copied().filter(|&i| i < n && i % 2 == part).collect()
    })
"""
    (d/'producer.rs').write_text(prefix+body+'}\n')
