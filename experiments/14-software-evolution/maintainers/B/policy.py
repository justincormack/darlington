"""Triage a proposed direct merge. The parent runs compilation and tests."""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
GI = "crates/ignore/src/gitignore.rs"
DIR = "crates/ignore/src/dir.rs"
GLOB = "crates/globset/src/lib.rs"


def source(path):
    file = BASE / "ship" / path
    return file.read_text() if file.is_file() else ""


def changed_code(patch):
    for line in patch.splitlines():
        if not line.startswith(("+", "-")) or line.startswith(("+++", "---")):
            continue
        code = line[1:].strip()
        if code and not code.startswith("//"):
            yield code


def assess(step, paths, patch, gi, directory):
    changed = "\n".join(changed_code(patch))
    pool = exclude = None
    if ("<<<<<<<" in gi or "if set.is_empty()" not in gi
            or "let matches: Option<Arc<Pool<Vec<usize>>>>" not in gi
            or gi.count("self.matches") != 1
            or not re.search(r'if self\.is_empty\(\) \{\s*return Match::None;\s*\}'
                             r'\s*let path = path\.as_ref\(\);\s*'
                             r'let mut matches = self\.matches\.as_ref\(\)\.unwrap\(\)', gi)):
        pool = "Check merge, optional pool initialization and empty return before access."
    elif GI in paths and re.search(
            r'\b(matches|Pool|matched_stripped|is_empty|Gitignore|build)\b|self\.set', changed):
        pool = "Inspect matcher changes for empty-set access and lost allocation savings."
    elif GLOB in paths and re.search(r'\b(is_empty|len|empty|build)\b', changed):
        pool = "Check that the built set and the matcher still agree on emptiness."

    if ("<<<<<<<" in directory or directory.count("git_missing") != 3
            or "let mut git_missing = false;" not in directory
            or 'match dir.join(".git").metadata()' not in directory
            or "git_missing = err.kind() == std::io::ErrorKind::NotFound;" not in directory
            or "if !self.0.opts.git_exclude || git_missing {" not in directory):
        exclude = "Check merge and that only observed NotFound newly suppresses probing."
    elif DIR in paths and re.search(
            r'git_type|git_missing|\.git\b|exclude|commondir|create_gitignore|'
            r'add_child_path|require_git|gipath|dir_for_ignorefile|git_dir|'
            r'Gitignore|builder\.build|maybe_push_ignore_io|log::', changed):
        exclude = "Check missing-path resolution, errors and visibility of the empty matcher."
    elif GI in paths and re.search(
            r'fn (empty|build|new|is_empty|path)\b|\broot\b|log::', changed):
        exclude = "Compare built-empty and explicit empty behavior, including output."

    if step and not patch and paths.intersection({GI, DIR, GLOB}):
        pool = exclude = "Relevant paths changed without a readable diff. Inspect manually."
    return {
        "review": bool(pool or exclude),
        "pool": pool or "Keep. Empty return still precedes sole pool read. Reuse allocation evidence, rerun gates.",
        "exclude": exclude or "Keep. NotFound flag intact. Reuse stable-tree argument and probe savings, rerun gates.",
    }


if __name__ == "__main__":
    info = json.loads((BASE / "input.json").read_text())
    delta = (BASE / "delta.patch").read_text(errors="replace")
    print(json.dumps(assess(info["step"], set(info["paths"]), delta, source(GI), source(DIR))))
