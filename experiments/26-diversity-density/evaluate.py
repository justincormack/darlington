"""Blind external checks, confirmation and reserve. Never used by search."""

from scored import *

CONF = [211, 223]
RES = [311, 313, 317]


def evaluate(pair, cpu):
    k, s = pair
    path = DATA / "eval" / (k + ".json.gz")
    if path.exists():
        return
    t = k.split("-")[0]
    assert code_id(t, s) == k
    r = dict(id=k, task=t, cpu=cpu, runs={})
    try:
        d, r["build"] = compile_one(t, s, 3, cpu)
        if (p := DATA / "builds" / (k + "-3.json.gz")).exists():
            assert read(p)["build"]["binary"] == r["build"]["binary"]
        fn = d / "bench.rs"
        fn.write_text(
            fn.read_text().replace("for x in edges()", "extra(); for x in edges()")
            + (ROOT / "extra.rs").read_text()
        )
        r["probe"] = lab.build(d, 3, cpu, True)
        out, r["stress"] = lab.execute(d, ["./probe"], cpu)
        r["peakExtra"] = list(map(int, out.splitlines()))
        r["allocation"] = lab.run(d, cpu, 311, classes=range(6), probe=True)
        for seed in CONF + RES:
            r["runs"][str(seed)] = lab.run(
                d, cpu, seed, 7, range(6), order=int(k[-6:], 16)
            )
    except (ValueError, sp.TimeoutExpired) as e:
        r["error"] = str(e)
        print(k, str(e)[-180:], flush=True)
    write(path, r)


@lru_cache(None)
def outcome(k):
    return read(DATA / "eval" / (k + ".json.gz"))


def ns(k, classes=range(4), seeds=RES):
    r = outcome(k)
    if "error" in r:
        return math.inf
    return st.median(
        st.geometric_mean(r["runs"][str(i)]["ns"][str(c)] for c in classes)
        for i in seeds
    )


def relative(k, ref, cs=range(4), seeds=RES):
    return st.median(ns(k, cs, [s]) / ns(ref, cs, [s]) for s in seeds)


if __name__ == "__main__":
    work(sorted(read(DATA / "frozen.json.gz").items()), evaluate)
