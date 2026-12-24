from common import *
import difflib
def edit(name,rel,before,after,n=1):
    path='crates/ignore/src/'+rel+'.rs'
    src=(W/'base'/path).read_text()
    assert src.count(before)==1
    change=difflib.unified_diff(src.splitlines(True),src.replace(before,after).splitlines(True),'a/'+path,'b/'+path,n=n)
    (E/'patches'/(name+'.patch')).write_text(''.join(change))
edit('pool','gitignore','''        Ok(Gitignore {
            set,
            root: self.root.clone(),
            globs: self.globs.clone(),
            num_ignores: nignore as u64,
            num_whitelists: nwhite as u64,
            matches: Some(Arc::new(Pool::new(|| vec![]))),''','''        // An empty set returns before matched_stripped needs scratch space.
        let matches: Option<Arc<Pool<Vec<usize>>>> = if set.is_empty() {
            None
        } else {
            Some(Arc::new(Pool::new(|| vec![])))
        };
        Ok(Gitignore {
            set,
            root: self.root.clone(),
            globs: self.globs.clone(),
            num_ignores: nignore as u64,
            num_whitelists: nwhite as u64,
            matches,''')
edit('exclude','dir','''        let git_type = if self.0.opts.require_git
            && (self.0.opts.git_ignore || self.0.opts.git_exclude)
        {
            dir.join(".git").metadata().ok().map(|md| md.file_type())''','''        let mut git_missing = false;
        let git_type = if self.0.opts.require_git
            && (self.0.opts.git_ignore || self.0.opts.git_exclude)
        {
            match dir.join(".git").metadata() {
                Ok(md) => Some(md.file_type()),
                Err(err) => {
                    git_missing = err.kind() == std::io::ErrorKind::NotFound;
                    None
                }
            }''')
p=E/'patches/exclude.patch'
first=p.read_text()
edit('exclude','dir','''        };

        let gi_exclude_matcher = if !self.0.opts.git_exclude {''','''        };

        // A missing .git cannot contain info/exclude on a stable tree.
        let gi_exclude_matcher = if !self.0.opts.git_exclude || git_missing {''')
p.write_text(first+''.join(p.read_text().splitlines(True)[2:]).replace('\n \n','\n\n'))
