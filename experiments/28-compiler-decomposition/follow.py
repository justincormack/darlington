"""Post-reserve sensitivity and single occurrence controls."""

from hold import *


def extensions():
    for k in ["b0", "b1", "c0", "c3"]:
        r = CASES[k]
        s = r["src"]
        if k == "b1":
            old = "_mm256_loadu_si256(x.add(i+4*k).cast())"
            new = "load_at(x,i+4*k)"
            s += "\nunsafe fn load_at(p:*const u64,j:usize)->__m256i{_mm256_loadu_si256(p.add(j).cast())}\n"
        else:
            old, new = (
                ("*p.add(k)", "load_at(p,k)")
                if k == "c3"
                else ("*x.add(i)", "load_at(x,i)")
            )
            s += "\nunsafe fn load_at(p:*const u64,j:usize)->u64{*p.add(j)}\n"
        assert old in s
        s = s.replace(old, new)
        CASES[k + "e"] = dict(
            r, key=k + "e", src=s, archive=k + " helper", sha=sha(s), split="helper"
        )


def follow(k):
    p = {"full": FULL}
    if k in ["hx", "g2"]:
        p["repeat"] = POL[DSET["all"]] if k == "hx" else "ordinary"
    else:
        if k.startswith(("b", "c")):
            p.update(
                min=GRID["min"],
                family=POL[DSET[CASES[k]["family"]]],
                cleanup=POL["inline-after"],
            )
        i = {"b0": 91, "b1": 22, "c0": 100, "c3": 22, "g0": 97, "h0": 22}.get(k)
        if i:
            p["drop" + str(i)] = without({i})
    r = dict(source=CASES[k], admission=admit(k), policies=p, placements={})
    assert r["admission"]["ok"]
    for pad in PADS:
        m = measure(
            k, list(p.values()), [701, 709, 719, 727, 733], 9, "follow-" + str(pad), pad
        )
        r["placements"][pad] = {}
        for a, t in p.items():
            r["placements"][pad][a] = dict(
                samples=m[t],
                ratios=ratios(m[t], m[FULL]),
                linked=build(k, t, pad),
                compiled=build(k, t),
            )
    if k.endswith("e"):
        r["prep"] = read(root(k) / "prep.json")
    write(D / "follow" / (k + ".json.gz"), r)


def analyse():
    for f in sorted((D / "follow").glob("*.json.gz")):
        r = read(f)
        for a in r["policies"]:
            for pad, w in r["placements"].items():
                z = w[a]
                g = z["linked"]["graph"]
                assert all(
                    q["binary"] == g["binary"] and q["status"] == 0
                    for q in z["samples"]
                )
                yield dict(
                    case=f.name.split(".")[0],
                    arm=a,
                    pad=pad,
                    binary=g["binary"],
                    entry=g["entry"],
                    size=g["size"],
                    mix_ns=round(
                        st.median(st.geometric_mean(x["ns"]) for x in z["samples"]), 2
                    ),
                    ratio=round(st.geometric_mean(z["ratios"]), 5),
                    worst=round(max(z["ratios"]), 5),
                    **{"r" + str(i): round(x, 5) for i, x in enumerate(z["ratios"])},
                )


if __name__ == "__main__":
    if "collect" in sys.argv:
        extensions()
        pool(follow, [(k,) for k in "b0 b1 c0 c3 b0e b1e c0e c3e hx g2 g0 h0".split()])
    table(D / "follow.csv", analyse())
