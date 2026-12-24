"""A third, prospective guard adapted from 14. Prove absence where the observation is made."""
from timing import *
def precise(tree):
    path=tree/PATH
    text=path.read_text()
    probe='            dir.join(".git").metadata().ok().map(|md| md.file_type())'
    gate='        let gi_exclude_matcher = if !self.0.opts.git_exclude {'
    start='        let git_type = if self.0.opts.'
    for line in [probe,gate,start]:assert text.count(line)==1
    text=text.replace(start,'        let mut missing = false;\n'+start)
    text=text.replace(probe,'''            match dir.join(".git").metadata() {
                Ok(md) => Some(md.file_type()),
                Err(err) => {
                    missing = err.kind() == std::io::ErrorKind::NotFound;
                    None
                }
            }''')
    path.write_text(text.replace(gate,gate[:-1]+'|| missing {'))
def build_control(i):
    root=W/'control'
    prepare(i,'A',root)
    precise(root)
    key=identity(files(root))
    g=gate(root,'control',i)
    assert g['fixtures']==load(file(i))['tests'][load(file(i))['A']['proposal']]['fixtures']
    assert witness(W/'tests-control/debug/rg')==witness(binary(i,'A'))
    t=time.monotonic()
    run('cargo','build','--bin','rg','--release','--locked','--offline','-j8','--target-dir',W/'empty',cwd=root)
    seconds=time.monotonic()-t
    exe=binary(i,'P')
    shutil.copy2(W/'empty/release/rg',exe)
    calls={}
    for a in 'ABCP':
        calls[a]=[]
        for k in range(3):
            trace=W/'stat'
            query(binary(i,a),'dev',k,extra=['strace','-c','-o',trace,'-e','statx'])
            calls[a].append(int(next(s.split()[3] for s in trace.read_text().splitlines() if s.endswith(' statx'))))
    dump(D/f'prevent-{i:02}.json',dict(step=i,gate=g,sha=sha(exe),tree=key,statx=calls,build_s=seconds))
if __name__=='__main__':
    for i in [0,14,15,30]:build_control(i)
    for i in [0,14,15,30]:measure(i,{a:binary(i,a) for a in 'ABCP'},'prevent')
