"""Check the two optional edits against today's executable reference."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
IGNORE = "crates/ignore/src/"
GI = IGNORE + "gitignore.rs"
DIR = IGNORE + "dir.rs"
GLOB = "crates/globset/src/lib.rs"


def code(s):
    # A narrow source tripwire for the inspected Rust idioms, not a parser.
    s = re.sub(r"(?m)^[ \t]*//.*", "", s)
    return " ".join(re.findall(r'"(?:\\.|[^"\\\n])*"|\w+|\S', s))


def source(tree, path):
    return code((ROOT / tree / path).read_text())


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def empty_match(gi):
    require(code("fn is_empty(&self) -> bool { self.set.is_empty() }") in gi,
            "emptiness no longer follows the compiled set")
    require(code("fn matched<P: AsRef<Path>>(&self, path: P, is_dir: bool,)"
                 " -> Match<&Glob> { if self.is_empty() { return Match::None; }") in gi,
            "check empty match before root inspection")


def pool():
    ref, gi = source("upstream", GI), source("ship", GI)
    # Invert just this alternative. The rest of the builder, including all
    # error handling, counts, roots and compiled patterns, must agree.
    make = "Some(Arc::new(Pool::new(|| vec![])))"
    change = code("let matches: Option<Arc<Pool<Vec<usize>>>> = "
                  "if set.is_empty() { None } else { " + make + " };")
    field = code("num_whitelists: nwhite as u64, matches,")
    old = code("num_whitelists: nwhite as u64, matches: " + make + ",")
    require(gi.count(change) == gi.count(field) == 1 and
            gi.replace(change + " ", "").replace(field, old) == ref,
            "pool alternative differs from the retained edit")
    require(change + " " + code("Ok(Gitignore { set,") in gi,
            "check identity of the set moved into the matcher")
    empty_match(gi)
    guarded = code("""
        fn matched_stripped<P: AsRef<Path>>(&self, path: P, is_dir: bool,)
        -> Match<&Glob> {
            if self.is_empty() { return Match::None; }
            let path = path.as_ref();
            let mut matches = self.matches.as_ref().unwrap().get();
    """)
    require(guarded in gi and gi.count(". matches ") == 1,
            "review every pool access for empty matchers")
    return "retain conditional pool, sole access guarded by same set; reuse empty-heavy prediction"


def exclude():
    ref, d = source("upstream", DIR), source("ship", DIR)
    prefix = code("let mut git_missing = false;")
    probe = code("""
        match dir.join(".git").metadata() {
            Ok(md) => Some(md.file_type()),
            Err(err) => {
                git_missing = err.kind() == std::io::ErrorKind::NotFound;
                None
            }
        }
    """)
    original = code('dir.join(".git").metadata().ok().map(|md| md.file_type())')
    skip = code("|| git_missing")
    require(d.count("git_missing") == 3 and
            d.replace(prefix + " ", "").replace(probe, original).replace(" " + skip, "") == ref,
            "metadata alternative differs from the retained edit")
    require(prefix + " " + code("let git_type = if self.0.opts.require_git && "
            "(self.0.opts.git_ignore || self.0.opts.git_exclude) {") + " " +
            probe + " " + code("} else { None };") in d,
            "check probe scope and unqueried state")
    require(code("""
        let gi_exclude_matcher = if !self.0.opts.git_exclude || git_missing {
            Gitignore::empty()
        } else {
            match resolve_git_commondir(dir, git_type) {
                Ok(git_dir) => {
                    let (m, err) = create_gitignore(
                        &dir, &git_dir, &["info/exclude"], self.0.opts.ignore_case_insensitive,
                    );
                    errs.maybe_push(err);
                    m
                }
    """) in d and code("""
        -> Result<PathBuf, Option<Error>> {
            let git_dir_path = || dir.join(".git");
            let git_dir = git_dir_path();
            if !git_type.map_or(false, |ft| ft.is_file()) {
                return Ok(git_dir);
            }
    """) in d, "review missing .git resolution and any new effects of skipping it")
    require(code("""
        -> (Gitignore, Option<Error>) {
            let mut builder = GitignoreBuilder::new(dir);
            let mut errs = PartialErrorBuilder::default();
            builder.case_insensitive(case_insensitive).unwrap();
            for name in names {
                let gipath = dir_for_ignorefile.join(name.as_ref());
                if cfg!(windows) || gipath.exists() {
                    errs.maybe_push_ignore_io(builder.add(gipath));
                }
            }
            let gi = match builder.build() {
                Ok(gi) => gi,
                Err(err) => { errs.push(err); GitignoreBuilder::new(dir).build().unwrap() }
            };
            (gi, errs.into_error_option())
    """) in d, "review absent file handling and diagnostics")
    require(d.count("git_exclude_matcher") == 5 and
            d.count(". git_exclude_matcher . matched (") == 2,
            "review observability of matcher root")
    gi = source("ship", GI)
    empty_match(gi)
    require(code("fn empty() -> Gitignore { Gitignore { set: GlobSet::empty(),") in gi
            and code("GitignoreBuilder { builder: GlobSetBuilder::new(),") in gi
            and code("let set = self.builder.build().map_err(") in gi,
            "check empty matcher initialization")
    gs = source("ship", GLOB)
    # Both observed constructors return a successful zero-length set.
    slice_build = code("fn build(&self) -> Result<GlobSet, Error> { GlobSet::new(&self.pats) }") in gs and code("""
        fn new(pats: &[Glob]) -> Result<GlobSet, Error> {
            if pats.is_empty() { return Ok(GlobSet { len: 0, strats: vec![] }); }
    """) in gs
    iter_build = code("fn build(&self) -> Result<GlobSet, Error> { GlobSet::new(self.pats.iter()) }") in gs and code("""
        fn new<I, G>(globs: I) -> Result<GlobSet, Error>
        where I: IntoIterator<Item = G>, G: AsRef<Glob>, {
            let mut it = globs.into_iter().peekable();
            if it.peek().is_none() { return Ok(GlobSet::empty()); }
    """) in gs
    require(code("fn new() -> GlobSetBuilder { GlobSetBuilder { pats: vec![] } }") in gs
            and (slice_build or iter_build)
            and code("fn empty() -> GlobSet { GlobSet { len: 0, strats: vec![] } }") in gs
            and code("fn is_empty(&self) -> bool { self.len == 0 }") in gs,
            "check empty builder result")
    return "retain NotFound skip, absent probe yields empty/no error; reuse missing-.git prediction"


def main():
    step = json.loads((ROOT / "input.json").read_text())
    changes = set(step["paths"])
    result = {"review": False}
    for name, check, deps in (("pool", pool, {GI, GLOB}),
                              ("exclude", exclude, {DIR, GI, GLOB, IGNORE + "lib.rs"})):
        try:
            message = check()
            if step["step"] and changes & deps:
                message += "; dependency touched, recheck CLI vs upstream"
            else:
                message += "; rerun gates"
        except (ValueError, OSError) as error:
            result["review"] = True
            message = f"hold for review against upstream: {error}"
        result[name] = message
    print(json.dumps(result))


if __name__ == "__main__":
    main()
