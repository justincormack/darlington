"""Blocked absolute-time diagnostic for the frozen nominations, separate binaries."""

from results25 import *


def compare():
    rng = random.Random(25001)
    out = []
    for b, q in it.product(range(1, 4), range(7)):
        a = winner(ready("A", b, DEAD[q], q), b, q)
        c = winner(ready("C", b, DEAD[q], q), b, q)
        cal = "cal" + str(b)
        ids = list(dict.fromkeys(i for i in [200, c, *PILOT_IDS] if fits(i, q)))
        todo = [("all", ids), (a, [0, 1])]
        if fits(cal, q):
            todo.append((cal, [0, 1]))
        seed = 310 + b
        for r in range(5):
            for key, idx in rng.sample(todo, len(todo)):
                d = WORK / key
                expected = (
                    read(DATA / "build.json")["files"] if key == "all" else get(key + "-native")["files"]
                )
                assert sha((d / "bench").read_bytes()) == expected["bench"]
                row = timed(d, idx, jobs(q, seed), seed, 3)
                # Keep generator seeds fixed in all paired repetitions.
                out.append(dict(b=b, q=q, r=r, key=key, ids=idx, row=row))
    write(DATA / "paired.json.gz", out)


def paired():
    raw = get("paired")
    for b, q in it.product(range(1, 4), range(7)):
        a = winner(ready("A", b, DEAD[q], q), b, q)
        c = winner(ready("C", b, DEAD[q], q), b, q)
        data = {}
        for x in raw:
            if x["b"] != b or x["q"] != q:
                continue
            for i in x["ids"]:
                index = i if x["key"] == "all" else (x["key"] if i else "base" + x["key"])
                data.setdefault(index, []).append(
                    st.geometric_mean(med(x["row"], i, j) for j in range(len(x["row"]["jobs"])))
                )
        times = {i: st.median(v) for i, v in data.items()}
        ref = min(v for i, v in times.items() if i in [200, *PILOT_IDS, "cal" + str(b)])
        yield dict(
            block=b,
            request=q + 1,
            A=a,
            C=c,
            aRatio=times[a] / ref,
            cRatio=times[c] / ref,
            overC=st.median(x / y for x, y in zip(data[a], data[c])),
            base=times["base" + a] / times[200],
        )


if __name__ == "__main__":
    compare()
    table(DATA / "paired.csv", paired())
