"""Apply frozen choices, including alternatives that fail replay or transfer."""

from search import *

SEEDS = [601, 613, 631, 647, 659]
PADS = [16, 48]
DSET = read(D / "decisions.json")["picks"]
POL = read(D / "candidates.json.gz")
POL.update(original="ordinary", standard="default<O3>", B="rustB")
# Test the narrow inlining explanation on fresh inputs. Never enters selection.
POL["inline-after"] = GRID["add-ipa"].replace(
    ",verify",
    ",function(sroa,early-cse,instcombine<max-iterations=1;no-verify-fixpoint>,simplifycfg),verify",
)


def assign(k):
    r = CASES[k]
    if r["lang"] == "s":
        return {"asm": "original"}
    fam = r["family"]
    a = {"full": "full", "min": "min", "original": "original", "corpus": DSET["all"]}
    if fam in DSET:
        donor = next(x for x in DONORS if CASES[x]["family"] == fam)
        a.update(family=DSET[fam], donor=DSET[donor])
        if k in DEV:
            a["self"] = DSET[k]
    if k in DEV:
        for n in [
            "no-ipa",
            "add-ipa",
            "no-vec",
            "no-loop",
            "no-both",
            "no-canon",
            "no-mem",
            "no-scalar",
            "inline-after",
        ]:
            a[n] = n
    if k == "h2":
        a.update(B="B", standard="standard")
    return a


def job(k):
    a = assign(k)
    good = admit(k)["ok"]
    if not good:
        # Additional diagnostic, excluded from all policy evaluations.
        a = {"full": "full", "standard": "standard", "original": "original"}
        if CASES[k]["lang"] == "rs":
            a["B"] = "B"
    cond = {}
    for pad in PADS:
        for shift in [False, True]:
            choices = {
                arm: n
                for arm, n in a.items()
                if not shift
                or arm
                in (
                    "full",
                    "min",
                    "corpus",
                    "family",
                    "self",
                    "donor",
                    "original",
                    "asm",
                )
            }
            label = ("shift" if shift else "reserve") + "-" + str(pad)
            v = measure(
                k,
                list(dict.fromkeys(POL[n] for n in choices.values())),
                [s + 1000 * shift for s in SEEDS],
                9,
                label,
                pad,
                shift,
            )
            cond[label] = {
                arm: v[POL[n]][0]["binary"] for arm, n in choices.items() if POL[n] in v
            }
    write(root(k) / "tested.json", dict(assignment=a, usable=good, cond=cond))
    print("done", k, good, flush=True)


def plan():
    write(
        D / "frozen.json.gz",
        dict(assignments={k: assign(k) for k in CASES}, policies=POL),
    )


if __name__ == "__main__":
    if "freeze" in sys.argv:
        plan()
    else:
        assert read(D / "frozen.json.gz") == dict(
            assignments={k: assign(k) for k in CASES}, policies=POL
        )
        keys = ["b1", "b2", "b3", "h0", "h1", "g0", "g1", "g2"]
        keys += [k for k in CASES if k not in keys]
        pool(job, [(k,) for k in keys])
