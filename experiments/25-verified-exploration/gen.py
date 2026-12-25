from common import *

OPS = ["post", "pre", "mask", "scale"]
CAP = {"full": "id", "half": "(fun n => n/2)", "zero": "(fun _ => 0)", "reuse": "id"}


def name(c):
    op, store, k = c
    return f"w{op}{store}{k}"


def group(k):
    if not 1 <= k <= 12:
        raise ValueError(k)
    return "a" if k == 1 else f"(twiceWith {group(k - 1)} a)"


def expr(c):
    op, store, k = c
    if store in ("write", "skip"):
        return f"direct {op} {str(store == 'skip').lower()}"
    return f"grouped {k} (fun a => {group(k)}) {op} {str(store == 'reuse').lower()} {CAP[store]}"


def source(cs):
    return "import Engine\n" + "".join(f"def {name(c)} : Kernel := {expr(c)}\n" for c in cs)


def engine(d):
    prep(d)
    shutil.copy(ROOT / "Engine.lean", d)
    run(d, "lean", "-j1", "-o", "Engine.olean", "-c", "Engine.c", "Engine.lean")


def bind(c):
    op, store, k = c
    if store in ("write", "skip"):
        return (
            f"theorem ok{name(c)} : Goal {name(c)} := direct_ok {op}_ok {str(store == 'skip').lower()}\n"
        )
    width = "(extend " * (k - 1) + "single" + ")" * (k - 1)
    return f"theorem ok{name(c)} : Goal {name(c)} := verified {width} {op}_ok {str(store == 'reuse').lower()} {CAP[store]}\n"


def library(d):
    shutil.copy(ROOT / "Family.lean", d)
    run(d, "lean", "-j1", "-o", "Family.olean", "Family.lean")


def certify(d, cs, proof=None, mod="Proof", extra=()):
    names = [(name(c), "ok" + name(c)) for c in cs] + list(extra)
    if proof is None:
        proof = "import Solution\nimport Family\n" + "".join(map(bind, cs))
    (d / (mod + ".lean")).write_text(proof)
    run(d, "lean", "-j1", "-o", mod + ".olean", mod + ".lean")
    check = (
        (ROOT.parent / "21-verified-development/Check.in")
        .read_text()
        .replace("import Solution", "import " + mod)
    )
    check = check.replace("EXAMPLES", "\n".join("example : Goal " + n + " := " + a for n, a in names))
    check = check.replace("ROOTS", ",".join("`" + n + ",`" + a for n, a in names))
    check = check.replace(
        "unless origin n == `Solution",
        f"unless origin n == (if roots.idxOf n % 2 == 0 then `Solution else `{mod})",
    )
    check = check.replace(
        "if origin m == `Solution then",
        "if [`Solution,`Engine,`Family,`Start,`Spec,`" + mod + "].contains (origin m) then",
    )
    (d / "Check.lean").write_text(check)
    out = run(d, "lean", "-j1", "Check.lean")
    assert out.endswith("ACCEPT\n")
    return out
