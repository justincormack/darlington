"""Freeze ordinary trees, then generate derived trees from the reference or from I."""
import tempfile
from pathlib import Path
import hashlib,json,os,shutil,subprocess as sp,sys,time,random,statistics as st
E=Path(__file__).resolve().parent
ROOT=E.parents[1]
W=Path(os.getenv('W',ROOT/'.lake/rust17')).resolve()
D=E/'data'
OLD=ROOT/'.lake/rust12'
RG='af60c2de9d85e7f3d81c78601669468cf02dabab'
APPS=['rg','unicode','grid']
NAMES=dict(rg='rg',unicode='unicode-table-generator',grid='activity-grid')
P=E.parent/'12-profile-guided-improvement/patches'
sys.path.insert(0,str(E.parent/'10-rust-compiler-optimisations'))
import variants
sys.path.pop(0)
ENV=dict(os.environ,RUSTUP_TOOLCHAIN='1.99.1',LC_ALL='C',GIT_CEILING_DIRECTORIES=str(W))
for k in ['RUSTFLAGS','CARGO_ENCODED_RUSTFLAGS','CARGO_TARGET_DIR','CARGO_INCREMENTAL','RUSTC_WRAPPER','RIPGREP_CONFIG_PATH','LLVM_PROFILE_FILE','RUSTC_WORKSPACE_WRAPPER']:
    ENV.pop(k,None)
assert not any(k.startswith('CARGO_PROFILE_') for k in ENV)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(s):return hashlib.sha256(s).hexdigest()
def load(p):return json.loads(p.read_bytes())
def save(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,sort_keys=True,indent=1)+'\n')
def ident(d):
    return digest(json.dumps({str(f.relative_to(d)):sha(f) for f in d.rglob('*') if f.is_file()},sort_keys=True).encode())
def replace(f,x,y):
    s=f.read_text()
    assert s.count(x)==1,(f,x)
    f.write_text(s.replace(x,y))
def patch(d,k):sp.run(['git','apply',P/(k+'.patch')],env=ENV,cwd=d,check=True)
def reference(app,d):
    if app=='rg':
        raw=sp.check_output(['git','-C',OLD/'rg','archive',RG])
        sp.run(['tar','xf','-'],input=raw,cwd=d,check=True)
    else:
        src=OLD/'tree/src/tools/unicode-table-generator' if app=='unicode' else E.parent/'06-rust-grid'
        shutil.copytree(src/'src',d/'src')
        shutil.copy(src/'Cargo.toml',d)
        shutil.copy(E/'unicode.lock' if app=='unicode' else src/'Cargo.lock',d/'Cargo.lock')
        if app=='grid':
            f=d/'src/main.rs'
            s=f.read_text().replace('    matched::{Matched, Native, Seen},\n','')
            s=s[:s.index('    match kind.as_str()')]+'''    match kind.as_str() {
        "service" => bench::<Owned>(c, &wire, reps),
        _ => Err("variant".into()),
    }
}
'''
            f.write_text(s)
def improve(app,d):
    if app=='rg':patch(d,'hyperlink')
    elif app=='grid':
        replace(d/'src/main.rs','idiomatic::Owned','borrowed::Borrowed')
        replace(d/'src/main.rs','bench::<Owned>','bench::<Borrowed>')
    else:
        f=d/'src/main.rs'
        s=f.read_text()
        f.write_text(s[:s.index('fn merge_ranges(')]+(E/'merge.rs').read_text())
def derive(app,d):
    if app=='rg':patch(d,'ignore')
    elif app=='grid':variants.change(d,'joined')
    else:
        f=d/'src/main.rs'
        s=f.read_text()
        f.write_text(s[:s.index('    for row in ucd_parse::UnicodeDataExpander')]+(E/'filter.rs').read_text()+s[s.index('        let general_category'):])
def edit(app,d,mode):
    f=d/'src/main.rs'
    if app=='rg':
        if mode=='caller':
            f=d/'crates/core/main.rs'
            s=f.read_text()
            f.write_text(s[:s.index('            for cause in err.chain()')]+'''            if err.chain().any(|e| {
                e.downcast_ref::<std::io::Error>()
                    .is_some_and(|io| io.kind() == std::io::ErrorKind::BrokenPipe)
            }) {
                return ExitCode::SUCCESS;
            }
'''+s[s.index('            eprintln_locked!("{:#}", err);'):])
        else:replace(d/'crates/ignore/src/gitignore.rs','        self.set.is_empty()\n','        self.len() == 0\n')
    if app=='grid':
        if mode=='caller':replace(f,'let reps: usize = count.parse().map_err(|_| "count")?;', 'let reps = count.parse::<usize>().map_err(|_| "invalid repetition count")?;')
        else:replace(d/'src/reduction.rs','words.iter().copied().fold(0, u64::wrapping_add)','words.iter().fold(0u64, |a, &x| a.wrapping_add(x))')
    if app=='unicode':
        if mode=='caller':replace(f,'Must provide path to write unicode tables to','Expected an output path for the Unicode tables')
        else:replace(d/'src/case_mapping.rs','in data.iter() {','in data {')
def tree(app,v):return W/'trees'/app/v
def freeze():
    meta={}
    for app in APPS:
        base=tree(app,'O')
        base.mkdir(parents=True)
        reference(app,base)
        direct=tree(app,'I')
        shutil.copytree(base,direct)
        improve(app,direct)
        derived=tree(app,'D')
        shutil.copytree(direct,derived)
        derive(app,derived)
        states={}
        for v in 'OID':
            with tempfile.TemporaryDirectory(dir=W) as temp:
                d=Path(temp)/'src'
                shutil.copytree(tree(app,v),d)
                ids=[ident(d)]
                for m in ['caller','inner']:
                    edit(app,d,m)
                    ids.append(ident(d))
                assert len(set(ids))==3
                states[v]=ids
        times=[]
        for _ in range(5):
            with tempfile.TemporaryDirectory(dir=W) as temp:
                d=Path(temp)/'src'
                shutil.copytree(base,d)
                for j,m in enumerate(['clean','caller','inner']):
                    if j:edit(app,d,m)
                    t=tempfile.TemporaryDirectory(dir=W)
                    out=Path(t.name)/'ship'
                    start=time.perf_counter_ns()
                    shutil.copytree(d,out)
                    improve(app,out)
                    derive(app,out)
                    assert ident(out)==states['D'][j]
                    times.append(time.perf_counter_ns()-start)
                    t.cleanup()
        meta[app]=dict(states=states,replay_ns=times,lock=sha(base/'Cargo.lock'))
    save(D/'sources.json',meta)
if __name__=='__main__':freeze()
