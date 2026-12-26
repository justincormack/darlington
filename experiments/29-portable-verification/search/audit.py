"""Retained submission and measurement checks. Writes summary CSV tables."""

from reserve import *
from statistics import median
from collections import Counter, defaultdict
from continuation import origin


def public_cost(r):
    at = r["attempts"]
    stages = defaultdict(float)
    for z in at:
        for k, dt, c in z["timing"]:
            stages[k] += dt
            stages[k + "CPU"] += c
    t = r["key"].split("-")[0]
    base = starter(t)["src"] if t != "extend" else origin()["src"]

    def first(cond):
        return min([round(z["end"], 3) for z in at if cond(z)], default="")

    return dict(
        key=r["key"],
        prep=r["prep"],
        elapsed=r["elapsed"],
        chargedMax=r["limit"],
        childCPU=r["childCPU"],
        attempts=len(at),
        sources=len({z["src"] for z in at if z["src"] != base}),
        passes=sum(z["seq"] != FULL for z in at),
        asm=sum(z["kind"] == "s" for z in at),
        ir=sum(z["kind"] == "ll" for z in at),
        tested=sum(z["tested"] for z in at),
        accepted=sum(z["ok"] for z in at),
        proofMiss=sum(z["tested"] and not z["ok"] for z in at),
        firstProof=first(lambda z: z["ok"]),
        firstEdit=first(lambda z: z["ok"] and z["src"] != base),
        firstCompetitive=first(lambda z: z["ok"] and z["score"] <= 1.05),
        firstEditWin=first(lambda z: z["ok"] and z["score"] < 1 and z["src"] != base),
        **{
            k: round(stages[k], 4)
            for k in [
                "compile",
                "link",
                "oracle",
                "public",
                "Lean",
                "local",
                "compileCPU",
                "linkCPU",
                "oracleCPU",
                "publicCPU",
                "LeanCPU",
                "localCPU",
            ]
        },
        **{
            k: (r["usage"] or {}).get(k, "")
            for k in ["input_tokens", "cached_input_tokens", "output_tokens"]
        },
    )


def tablerows(g):
    # As in tables27.py, inspect low 3 bits of used pairs only at RIP-relative LEA addresses.
    mem = {}
    for l in g["const"].splitlines():
        m = re.match(r" ([0-9a-f]+) (.{35})", l)
        if m:
            data = bytes.fromhex(m[2])
            mem.update({int(m[1], 16) + i: v for i, v in enumerate(data)})
    for addr in re.findall(r"lea\s+.*?\[rip.*?\]\s*# ([0-9a-f]+)", g["asm"]):
        for size in [1, 4]:
            ok = True
            for mask in range(16):
                pairs = [j for j in range(8) if (mask >> (j // 2)) & 1]
                for k, v in enumerate(pairs):
                    a = int(addr, 16) + (8 * mask + k) * size
                    if a not in mem or mem[a] & 7 != v:
                        ok = False
            if ok:
                return size
    return ""


def measurements(data):
    spec = data["spec"]
    rows = []
    scores = {}
    for i, b in data["results"].items():
        if not b["ok"]:
            scores[i] = dict(
                worst="",
                pad0="",
                pad32="",
                competitive=False,
                improved=False,
                sensitive="",
            )
            continue
        z = spec["builds"][i]
        t = z["t"]
        ref = spec["names"][t]
        placements = []
        for p in map(str, PADS):
            g = b["links"][p]
            same = g["binary"] == data["results"][ref]["links"][p]["binary"]
            samples = [
                r for r in data["measurements"] if r["worker"] == i and r["pad"] == p
            ]
            assert sorted(r["seed"] for r in samples) == sorted(SEEDS)
            for r in samples:
                for k in ["workerRun", "refRun"]:
                    assert (
                        r[k]["ns"] == times(r[k]["raw"]) and len(r[k]["raw"]) == 17 * 4
                    )
            ratios = []
            width = tablerows(g) if t == "compact" else ""
            for j in range(4):
                actual = [r["workerRun"]["ns"][j] for r in samples]
                baseline = [r["refRun"]["ns"][j] for r in samples]
                values = [x / y for x, y in zip(actual, baseline)]
                ratio = 1 if same else median(values)
                ratios.append(ratio)
                rows.append(
                    dict(
                        build=i,
                        pad=p,
                        entry=g["entry"] % 64,
                        width=width,
                        cls=j,
                        ns=median(actual),
                        ref_ns=median(baseline),
                        ratio=ratio,
                        min=min(values),
                        max=max(values),
                        binary=g["binary"],
                    )
                )
            placements.append(max(ratios))
        assert len({g["entry"] % 64 for g in b["links"].values()}) == 2
        w = max(placements)
        scores[i] = dict(
            worst=round(w, 6),
            pad0=round(placements[0], 6),
            pad32=round(placements[1], 6),
            competitive=w <= 1.05,
            improved=w < 1,
            sensitive=(min(placements) < 1 <= w or min(placements) <= 1.05 < w),
        )
    return rows, scores


def derive(data):
    spec = specifications()
    assert spec == data["spec"]
    assert set(spec["builds"]) == set(data["results"])
    assert set(spec["proofs"]) == set(data["proofs"])
    for key, p in data["proofs"].items():
        assert p["witness"] == starter(p["t"])["witness"]
        assert set(p["axes"].split(", ")) <= {
            "propext",
            "Classical.choice",
            "Quot.sound",
        }
        assert all(p[k] == v for k, v in spec["proofs"][key].items())
        if p["arm"] == "C":
            assert "error" in p["without"]
    for key, b in data["results"].items():
        z = spec["builds"][key]
        if b["ok"]:
            assert b["obj"] == z.get("obj", b["obj"])
            assert b["links"]["0"]["binary"] == z.get(
                "binary", b["links"]["0"]["binary"]
            )
            for g in b["links"].values():
                assert g["witness"] == starter(z["t"])["witness"]
    rows, scores = measurements(data)
    curves = []
    for r in sessions():
        for v in choices(r):
            z = code(r, v["pick"])
            i = uid(r["job"][0], z)
            curves.append(dict(**v, build=i, kind=z["kind"], seq=z["seq"], **scores[i]))
    contrasts = []
    for label, i in spec["names"].items():
        z = spec["builds"][i]
        contrasts.append(
            dict(label=label, build=i, kind=z["kind"], seq=z["seq"], **scores[i])
        )
    allr = list(sessions()) + [r for r, v, z in extension()]
    assert len({r["thread"] for r in allr}) == 14
    return dict(
        classes=rows,
        curves=curves,
        contrasts=contrasts,
        costs=[public_cost(r) for r in allr],
    )


if __name__ == "__main__":
    data = read(DATA / "reserve.json.gz")
    output = derive(data)
    for name0, rows in output.items():
        f = DATA / (name0 + ".csv")
        if "write" in sys.argv:
            table(f, rows)
        assert records(f) == [{k: str(v) for k, v in row.items()} for row in rows]
    print(
        "costs",
        len(output["costs"]),
        "proofs",
        len(data["proofs"]),
        "builds",
        len(data["results"]),
        "pairs",
        len(data["measurements"]),
        "classes",
        len(output["classes"]),
    )
