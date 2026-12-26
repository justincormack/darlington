"""Represent one printed LLVM pipeline as nested managers and indexed leaves."""

from corpus import *

FULL = read(D / "pilot-b0.json.gz")["pipeline"]


def parse(s):
    def nested(it):
        out = []
        for word in it:
            if word == ")":
                return out
            if word == "(":
                out[-1] = (out[-1], nested(it))
            else:
                out.append(word)
        return out

    return nested(iter(re.findall("[()]|[^(),]+", s)))


def leaves(tree):
    for node in tree:
        if isinstance(node, tuple):
            yield from leaves(node[1])
        else:
            yield node


def family(token):
    name = token.split("<")[0]
    for code, names in {
        "vec": "vector-combine loop-vectorize slp-vectorizer",
        "loop": "loop-rotate loop-simplifycfg loop-instsimplify licm simple-loop-unswitch loop-idiom indvars extra-simple-loop-unswitch-passes loop-deletion loop-unroll-full loop-unroll loop-distribute loop-interchange loop-sink",
        "ipa": "inline function-attrs argpromotion deadargelim rpo-function-attrs ipsccp inferattrs",
        "scalar": "gvn sccp bdce adce early-cse correlated-propagation reassociate constraint-elimination jump-threading dfa-jump-threading",
        "mem": "sroa dse memcpyopt mldst-motion loop-load-elim",
        "canon": "mem2reg instcombine aggressive-instcombine simplifycfg instsimplify",
    }.items():
        if name in names.split():
            return code
    return "fixed"


TREE = parse(FULL)
LEAVES = list(leaves(TREE))


def without(drop):
    it = iter(range(len(LEAVES)))

    def flatten(tree):
        out = []
        for n in tree:
            if isinstance(n, tuple):
                sub = flatten(n[1])
                if sub:
                    out.append(n[0] + "(" + sub + ")")
            elif next(it) not in drop:
                out.append(n)
        return ",".join(out)

    return flatten(TREE)


assert without(set()) == FULL
GROUPS = "ipa mem canon scalar loop vec".split()


def remove(*groups):
    return {i for i, v in enumerate(LEAVES) if family(v) in groups}


BASE = "always-inline,function(mem2reg,instcombine<max-iterations=1;no-verify-fixpoint>,simplifycfg)"
ROT = "function(loop(loop-rotate),loop-unroll)"
VEC = "function(loop-vectorize,slp-vectorizer)"
ADD = {
    "ipa": "cgscc(inline)",
    "mem": "function(sroa,memcpyopt,dse)",
    "scalar": "function(early-cse,gvn,adce)",
    "loop": ROT,
    "vec": VEC,
    "both": ROT + "," + VEC,
}
GRID = {
    "full": FULL,
    "min": BASE + ",verify",
    **{"add-" + k: BASE + "," + v + ",verify" for k, v in ADD.items()},
    **{"no-" + g: without(remove(g)) for g in GROUPS},
    "no-both": without(remove("loop", "vec")),
}


def count(policy):
    return sum(
        not v.startswith(("verify", "require<", "invalidate<"))
        for v in leaves(parse(policy))
    )


if __name__ == "__main__":
    print(len(GRID), len(LEAVES), Counter(map(family, LEAVES)))
    table(
        D / "membership.csv",
        [dict(index=i, group=family(q), pass_name=q) for i, q in enumerate(LEAVES)],
    )
    write(D / "grid.json", GRID)
