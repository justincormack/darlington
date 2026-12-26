"""Aggregate native effort from per-process and in-process records."""

from audit import *


def totals(rows):
    return [1000 * sum(x[k] for x in rows) for k in ("wall", "cpu")]


def rows():
    out = []
    measure = {}

    def add(phase, batch):
        row = totals(batch)
        measure.setdefault(phase, []).extend(batch)
        return row

    pilot = json.loads((ROOT / "pilot.json").read_text())
    add("pilot", [c for r in pilot.values() for c in r["compile"] + r["guardlog"]])
    controls = read(LOCAL)["controls"]
    edit = controls["edit"]
    add(
        "endpoint controls",
        [controls[k]["oracle"] for k in ("branch", "mask")]
        + edit["build"]["compile"]
        + edit["build"]["link"]
        + edit["tests"]["guard"]
        + [edit["local"]]
        + [p[a] for p in edit["tests"]["probes"] for a in ("static", "oracle")],
    )
    add("endpoint truth table", [read(LOCAL)["lemma"]])
    for r in read(ROOT / "draft.json.gz")["checks"].values():
        add(
            "pre-format run",
            r["guard"] + [p[key] for p in r["probes"] for key in ("static", "oracle")],
        )
    audit = read(AUDIT)
    add("fresh audit", [audit["equations"]])
    for name, r in read(DATA)["builds"].items():
        check = read(RESULT)["checks"][name]
        local = read(LOCAL)["checks"].get(name, [])
        a = audit["checks"][name]
        record = dict(build=name, placements=len(check["probes"]))
        groups = {
            "compile": r["compile"],
            "link": r["link"],
            "oracle": [p["oracle"] for p in check["probes"]],
            "static": [p["static"] for p in check["probes"]],
            "local": local,
            "assess256": [p["check"]["256"] for p in check["probes"]],
            "assess4096": [p["check"]["4096"] for p in check["probes"]],
            "guard4096": check["guard"][:2],
            "guard256": check["guard"][2:],
            "fresh audit": a["build"]["compile"]
            + a["build"]["link"]
            + a["edges"]["cmd"]
            + a["checks"]["guard"]
            + a.get("local", [])
            + [p[key] for p in a["checks"]["probes"] for key in ("oracle", "static")]
            + [
                p["check"][limit]
                for p in a["checks"]["probes"]
                for limit in ("4096", "256")
            ],
        }
        for phase, batch in groups.items():
            wall, cpu = add(phase, batch)
            for k, v in [("wall", wall), ("cpu", cpu)]:
                record[phase + "_" + k + "_ms"] = round(v, 5) if batch else ""
        out.append(record)
    for mix in ("many", "few"):
        add(mix + " times", [x for x in read(RAW) if x["mix"] == mix])
    return out, [
        dict(phase=k, wall_ms=round(totals(xs)[0], 4), cpu_ms=round(totals(xs)[1], 4))
        for k, xs in measure.items()
    ]


if __name__ == "__main__":
    detail, aggregate = rows()
    print(render(aggregate))
    for name, result in (("costs", detail), ("aggregate", aggregate)):
        p = ROOT / (name + ".csv")
        if "--write" in sys.argv:
            p.write_text(render(result))
        else:
            assert p.read_text() == render(result)
