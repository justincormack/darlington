from common import *
H=Path(os.getenv('HISTORY',E.parents[1]/'.lake/rust15/history'))
OLD='ba535fb5a34f6d703fc652e8dfc23c0fed78fc74'
NEW='009dda1488ac6a01725b3e49ec9b81a1edf8036d'
SRC='crates/ignore/src/'
def git(*args):return sp.check_output(['git','-C',H,*args])
def get(name,rev=OLD):return git('show',rev+':'+SRC+name).decode()
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def selection(t):
    expr={'relaxed':'required && (ignore || exclude)','covered':'ancestor || exclude'}[t]
    return change((M/'selection.rs').read_text(),'LOCAL',expr)
guard='let gi_exclude_matcher = if !self.0.opts.git_exclude'
def shortcut(s):
    return change(s,guard+' {',guard+' || git_type.is_none() {')
def reference():
    query='crate::policy::Queries::new(self.0.opts.git_ignore, self.0.opts.git_exclude, self.0.opts.require_git)'
    s=get('dir.rs')
    for start,end,after in [('igtmp.has_git = if','            ig = Ignore','igtmp.has_git = '+query+'.parent(parent);'),
                             ('let git_type = if','        let has_git','let git_type = '+query+'.child(dir);')]:
        s=s[:s.index(start)]+after+'\n'+s[s.index(end):]
    return s
def repaired(t):
    if t=='covered':return shortcut(reference())
    return change(reference(),guard+' {',guard+' || (self.0.opts.require_git && git_type.is_none()) {')
def fill(d,t,g):
    for name in ['ISSUE.md','policy.rs']:shutil.copyfile(M/name,d/name)
    (d/'dir.rs').write_text(shortcut(get('dir.rs')))
    (d/'reference.rs').write_text(reference())
    (d/'selection.rs').write_text(selection(t))
    (d/'walk.rs').write_text(get('walk.rs'))
    if 'S' in g:shutil.copyfile(M/'summary.md',d/'summary.md')
    if 'P' in g:shutil.copyfile(M/'Model.lean',d/'Model.lean')
    if g=='R':
        shutil.copyfile(M/'request.py',d/'request.py')
        with (d/'ISSUE.md').open('a') as f:
            f.write("""
Optional archived material is available here with
python3 request.py summary or python3 request.py proof.
Either command retrieves and displays the corresponding record.
""")
def schedule():
    rng=random.Random(191947)
    blocks=[]
    for rep in (1,2):
        block=[dict(task=t,group=g,rep=rep) for t in ['relaxed','covered'] for g in ['B','S','P','SP','R']]
        rng.shuffle(block)
        for i,row in enumerate(block,1):row['id']=f's{10*(rep-1)+i:02}'
        blocks.append(block)
    return blocks
def signatures():
    with tempfile.TemporaryDirectory() as tmp:
        m={}
        for row in schedule()[0]:
            k=row['task']+row['group']
            d=Path(tmp)/k
            d.mkdir()
            fill(d,row['task'],row['group'])
            m[k]=files(d)
        return m
if __name__=='__main__':
    save(D/'packets.json',signatures())
    save(D/'plan.json',schedule())
