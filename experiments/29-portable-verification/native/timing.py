"""Frozen E27 bitmap benchmark at two placements and query counts."""

import os
import random
import csv
from statistics import median
from endpoint import *

RAW = ROOT / "timing.json.gz"
SUMMARY = ROOT / "timing.csv"
SPLIT = ROOT / "seeds.json"
NAMES = ["b0-ordinary", "p9-ordinary"]


def pairs():
    if not SPLIT.exists():
        values = random.SystemRandom().sample(range(1000000, 10000000), 19)
        SPLIT.write_text(
            json.dumps(
                dict(order=values[0], many=values[1:10], few=values[10:]), indent=2
            )
            + "\n"
        )
    v = json.loads(SPLIT.read_text())
    rng = random.Random(v["order"])
    for mix in ("many", "few"):
        batch = [(mix, pad, seed) for pad in (0, 32) for seed in v[mix]]
        rng.shuffle(batch)
        for mix, pad, seed in batch:
            for name in rng.sample(NAMES, 2):
                yield mix, pad, seed, name


def sibling():
    fields = list(
        map(
            int,
            next(
                x
                for x in Path("/proc/stat").read_text().splitlines()
                if x.startswith("cpu11 ")
            ).split()[1:9],
        )
    )
    return sum(fields) - sum(fields[3:5])


def collect():
    os.sched_setaffinity(0, {3})
    m = read(DATA)["builds"]
    local = read(LOCAL)["checks"]
    probes = read(RESULT)["checks"]
    rows = []
    for mix, pad, seed, name in pairs():
        d = W / name
        index = pad // 32
        p = m[name]["programs"][index]
        bound = probes[name]["probes"][index]
        assert (
            local[name][index]["result"]["binary"]
            == p["binary"]
            == digest(d / p["file"])
        )
        assert not bound["oracle"]["status"] and probes[name]["status"]["4096"] == [
            0,
            0,
        ]
        assert assess(d / p["file"], bound["static"]["result"], 4096) == "fits"
        args = [
            "/usr/bin/time",
            "-f",
            "%M %c %w",
            "-o",
            "usage",
            "./" + p["file"],
            "7" if mix == "many" else "-7",
            str(seed),
        ]
        log = []
        s = sibling()
        raw = run(d, log, args)
        delta = sibling() - s
        rss, preempt, yielded = map(int, (d / "usage").read_text().split())
        trials = [list(map(int, x.split())) for x in raw.splitlines()]
        rows.append(
            dict(
                mix=mix,
                pad=pad,
                seed=seed,
                name=name,
                binary=p["binary"],
                entry=p["entry"],
                sibling=delta,
                rows=trials,
                rssKiB=rss,
                preempt=preempt,
                yielded=yielded,
                **log[0],
            )
        )
    archive(RAW, rows)


def summary(data):
    manifest = read(DATA)["builds"]
    stats = {}
    assert len(data) == 72
    for expected, r in zip(pairs(), data, strict=True):
        mix, pad, seed, name = expected
        assert tuple(r[k] for k in ("mix", "pad", "seed", "name")) == expected
        prog = manifest[name]["programs"][pad // 32]
        assert (
            r["binary"] == prog["binary"]
            and r["entry"] == prog["entry"]
            and not r["status"]
        )
        assert len(r["rows"]) == 28
        for k in range(4):
            values = [ns / n for kind, first, ns, n in r["rows"] if k == kind]
            assert len(values) == 7
            stats.setdefault((mix, pad, k), {}).setdefault(seed, {})[name] = median(
                values
            )
    rows = []
    for (mix, pad, k), groups in sorted(stats.items()):
        assert len(groups) == 9
        values = list(groups.values())
        ratio = [x[NAMES[1]] / x[NAMES[0]] for x in values]
        rows.append(
            dict(
                mix=mix,
                pad=pad,
                kind=k,
                b0_ns=median(r[NAMES[0]] for r in values),
                p9_ns=median(r[NAMES[1]] for r in values),
                p9_b0=median(ratio),
                minimum=min(ratio),
                maximum=max(ratio),
                p9_faster=sum(v < 1 for v in ratio),
            )
        )
    return rows


def render(rows):
    import io

    f = io.StringIO()
    c = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    c.writeheader()
    c.writerows(rows)
    return f.getvalue()


if __name__ == "__main__":
    collect()
    result = render(summary(read(RAW)))
    print(result)
    SUMMARY.write_text(result)
