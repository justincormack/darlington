"""Freeze the first representative of each algorithm, in discovery order."""

from scored import *

labels = {
    "lookup-1": ["dense", "chains+dense", "chains+offset", "chains+dense"],
    "pipeline-3": ["neutral", "hot", "blocks", "dispatch"],
    "lookup-2": ["dense", "chains+dense", "linear+dense", "history+dense"],
    "lookup-3": ["dense", "chains", "chains+dense", "chains+dense"],
    "pipeline-1": ["neutral", "banks", "hot", "blocks"],
    "pipeline-2": ["neutral", "runs", "hot", "blocks"],
}


def portfolio(t, b):
    s = seed_src(t, BASE[t])
    key = personal(t, b)
    r = getlive(t, "discover", b)

    def item(src, score, f, j, end):
        return dict(
            src=src,
            score=score,
            family=f,
            file=f"p{j + 1}.rs",
            attempt=j,
            end=end,
            id=code_id(t, src),
        )

    rows = [item(s, train_score(t, s, 101 + b), BASE[t], -1, 0)]
    good = valid(r, 90)
    assert len(good) == len(labels[key])
    for (j, a), f in zip(good, labels[key]):
        if f not in [p["family"] for p in rows] and len(rows) < 5:
            rows.append(
                item(a["src"], lab.score(a["run"]), f, j, a["end"] - r["start"] / 1e9)
            )
    return rows


def freeze():
    groups = {personal(t, b): portfolio(t, b) for t in TASKS for b in range(1, 4)}
    write(DATA / "portfolios.json.gz", groups)
    for k, rows in groups.items():
        print(k, len(rows), min(rows, key=lambda r: r["score"])["family"])


def blocks():
    for t in TASKS:
        for b in range(1, 4):
            yield t, b


def all_jobs():
    items = {(t, s, o): [t, s, o, seeds, screen] for t, s, o, seeds, screen in matrix()}
    for t, b in blocks():
        for p in read(DATA / "portfolios.json.gz")[personal(t, b)]:
            for name, s in configurations(p["src"]):
                for o in range(4) if name == "base" else [3]:
                    row = items.setdefault((t, s, o), [t, s, o, [], False])
                    row[4] |= name == "base"
                    if o == 3 and 101 + b not in row[3]:
                        row[3].append(101 + b)
    out = list(items.values())
    random.Random(2603).shuffle(out)
    return out


if __name__ == "__main__":
    if "train" in sys.argv:
        items = all_jobs()
        print(len(items), "compiler jobs", flush=True)
        work(items, train_one)
    else:
        freeze()
