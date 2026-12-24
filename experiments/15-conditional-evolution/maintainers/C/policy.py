"""Compare the retained branches against the reviewed applicability evidence."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TARGET = "crates/ignore/src/dir.rs"
EVIDENCE = ROOT / "evidence.json"


def function(src, name):
    # Match the outer indentation. Fail closed if a witness becomes ambiguous.
    pattern = r"^( *)(?:pub )?fn " + re.escape(name) + r"[(<].*?^\1\}"
    hits = list(re.finditer(pattern, src, re.M | re.S))
    if len(hits) != 1:
        raise ValueError("missing or ambiguous function " + name)
    return hits[0][0]


def properties(tree):
    directory = (tree / TARGET).read_text()
    git = (tree / "crates/ignore/src/gitignore.rs").read_text()
    glob = (tree / "crates/globset/src/lib.rs").read_text()
    errors = (tree / "crates/ignore/src/lib.rs").read_text()
    prop = {
        "probe and local excludes": function(directory, "add_child_path"),
        "missing exclude file": function(directory, "create_gitignore"),
        "resolution without a type": function(directory, "resolve_git_commondir").split("let file =", 1)[0],
        "exclude matcher observations": "\n".join(re.findall(
            r"git_exclude_matcher\b\s*(?:\.[^;]*?\(|[^\n]*)", directory)),
        "empty errors": function(errors, "maybe_push") + "\n" + function(errors, "into_error_option"),
    }
    builder = git.split("impl GitignoreBuilder {", 1)[1].split("\n}", 1)[0]
    for name in ("empty", "is_empty", "matched"):
        prop["Gitignore." + name] = function(git, name)
    for name in ("new", "build", "case_insensitive"):
        prop["GitignoreBuilder." + name] = function(builder, name)
    for name in ("empty", "is_empty"):
        prop["GlobSet." + name] = function(glob, name)
    glob_builder = glob.split("impl GlobSetBuilder {", 1)[1].split("\n}", 1)[0]
    prop["empty GlobSetBuilder"] = function(glob_builder, "new") + "\n" + function(glob_builder, "build")
    prop["zero patterns"] = glob.split("fn new(pats:", 1)[1].split("let mut lits", 1)[0]
    return {key: [line.strip() for line in piece.splitlines()
                  if line.strip() and not line.lstrip().startswith("//")]
            for key, piece in prop.items()}


def check():
    upstream = ROOT / "upstream"
    ship = ROOT / "ship"
    patch = (ROOT / "skip.patch").read_text()
    reviewed = json.loads(EVIDENCE.read_text())
    if patch != reviewed["patch"]:
        return True, "Independent patch differs from the reviewed version"
    # Compare expected edit by content, ignoring line offsets in the hunk.
    body = patch.splitlines(keepends=True)[3:]
    before = "".join(line[1:] for line in body if line[0] in "- ")
    after = "".join(line[1:] for line in body if line[0] in "+ ")
    reference = (upstream / TARGET).read_text()
    if reference.count(before) != 1 or reference.replace(before, after) != (ship / TARGET).read_text():
        return True, "Candidate does not reproduce the reviewed edit uniquely"
    current = properties(upstream)
    changed = [k for k in current if current[k] != reviewed["properties"].get(k)]
    if changed:
        return True, "Recheck applicability of " + ", ".join(changed[:3])
    return False, "Patch reproduced. Probe, absent-path resolution, errors and empty matching still match reviewed evidence."


if __name__ == "__main__":
    try:
        review, reason = check()
    except (OSError, ValueError, IndexError, KeyError) as error:
        review, reason = True, "Cannot verify evidence: " + str(error)[:120]
    print(json.dumps(dict(review=review, reason=reason)))
