"""Routine triage for the local edit in ignore/src/dir.rs."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = Path("crates/ignore/src")
BEFORE = "        let gi_exclude_matcher = if !self.0.opts.git_exclude {"
AFTER = """        // When excludes are enabled this routine has probed .git.
        let gi_exclude_matcher = if !self.0.opts.git_exclude || git_type.is_none()
        {"""


def sections(directory, gitignore):
    """Read the relevant production code, ignoring blank lines and line comments."""
    def span(src, begin, end):
        i = src.index(begin)
        return src[i:src.index(end, i + len(begin))]

    yield "probe", span(directory, "fn add_child_path(", "let mut errs")
    yield "local excludes", span(directory, "let gi_exclude_matcher =", "let ig = IgnoreInner")
    yield "common directory fallback", span(directory, "fn resolve_git_commondir(", "File::open(")
    yield "missing path handling", span(directory, "fn create_gitignore<", "fn resolve_git_commondir(")
    yield "uses", "\n".join(line for line in directory.splitlines()
                            if "git_type" in line or "git_exclude_matcher" in line)
    for name in ("empty(", "is_empty(", "matched<", "new<", "build("):
        src = gitignore
        if name in ("new<", "build("):
            src = src[src.index("impl GitignoreBuilder {"):]
        yield "Gitignore " + name, span(src, "pub fn " + name, "\n    }")


def fingerprints(directory):
    gitignore = (ROOT / "upstream" / SRC / "gitignore.rs").read_text()
    for label, body in sections(directory, gitignore):
        code = "\n".join(line.strip() for line in body.splitlines()
                         if line.strip() and not line.lstrip().startswith("//"))
        yield label, sha256(code.encode()).hexdigest()[:16]


REVIEWED = {'probe': 'fb25ceb20385b0b7',
 'local excludes': '3f214d681fe8ff8c',
 'common directory fallback': 'd19d1f049de80476',
 'missing path handling': '69149087050ae557',
 'uses': '57efb81f61bba27b',
 'Gitignore empty(': 'c9abef4db6167675',
 'Gitignore is_empty(': 'ad566bc968e662db',
 'Gitignore matched<': '89c0c71a4d458913',
 'Gitignore new<': '8cb7a6ad96608770',
 'Gitignore build(': '16f90ad3ed052cc3'}


def decide():
    original = (ROOT / "upstream" / SRC / "dir.rs").read_text()
    candidate = (ROOT / "ship" / SRC / "dir.rs").read_text()
    if original.count(BEFORE) != 1 or candidate != original.replace(BEFORE, AFTER):
        return True, "The merged diff no longer matches the reviewed local guard."
    for name, digest in fingerprints(original):
        if REVIEWED.get(name) != digest:
            return True, f"{name} changed. Recheck the absent .git case."
    return False, "Only the local guard differs in dir.rs. Probe, fallback and empty matching still match reviewed code."


if __name__ == "__main__":
    try:
        review, reason = decide()
    except (OSError, ValueError) as err:
        review, reason = True, f"Unable to locate reviewed code: {err}"
    print(json.dumps(dict(review=review, reason=reason)))
