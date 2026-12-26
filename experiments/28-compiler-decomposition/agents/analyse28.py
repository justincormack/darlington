"""Compute paired class medians and pool placements only after pairing."""

from reserve import *
from statistics import geometric_mean as gm, median
from functools import lru_cache
from collections import defaultdict
from math import log


@lru_cache(maxsize=1)
def db():
    return read(DATA / "reserve.json.gz")


def uid(s):
    return db()["keys"][s]


def result(s):
    return db()["results"][uid(s)]


def task(s):
    return db()["cases"][uid(s)]["t"]


def ref(s):
    return task(s) + "/full"


def artifact(s, reg, pad):
    return result(s)["artifacts"][f"{reg}-{pad}"]


@lru_cache(maxsize=1)
def indexed():
    idx = {}
    for r in db()["measurements"]:
        k = (r["h"], r["tag"], r["seed"])
        assert k not in idx
        idx[k] = r
    return idx


def obs(label, reg, pad, seed):
    return indexed()[(artifact(label, reg, pad)["bin"], f"{reg}-{pad}", seed)]


def compare(label, reg="original", pads=PADS, reference=None, exclude_busy=False):
    if reference is None:
        reference = ref(label)
    if any(result(s)["status"] != "ok" for s in [label, reference]):
        return None
    ratios = []
    ns = []
    for pad in pads:
        pairs = [(obs(label, reg, pad, i), obs(reference, reg, pad, i)) for i in SEEDS]
        if exclude_busy:
            pairs = [(a, b) for a, b in pairs if not a["busy"] and not b["busy"]]
        if not pairs:
            return None
        ratios.append(
            [median(x["ns"][c] / y["ns"][c] for x, y in pairs) for c in range(4)]
        )
        ns.append([median(x["ns"][c] for x, y in pairs) for c in range(4)])
    r = [gm(y) for y in zip(*ratios)]
    n = [gm(y) for y in zip(*ns)]
    return dict(
        gm=gm(r),
        worst=max(r),
        qualifies=int(max(r) <= 1.05),
        ns=n,
        ratios=r,
        mean_ns=gm(n),
    )


def metric(s, f, default="", **kwargs):
    z = compare(s, **kwargs)
    if z is None:
        return default
    return round(z[f], 6)


def sessions_table():
    for r in sessions():
        t, a, b, c = r["job"]
        at = r["attempts"]
        usage = r.get("usage") or {}
        special = [x for x in at if x["passes"] != base or x["source"] != "rs"]
        cmds = [z[0] for z in r["commands"] if len(z) > 1]
        mentions = {
            f: sum(f in s for s in cmds)
            for f in ("notes.txt", "trace.txt", "delta.txt", "changes.ll", "early.ll")
        }
        yield dict(
            session=r["key"],
            task=t,
            arm=a,
            block=b,
            cpu=c,
            elapsed=r["elapsed"],
            status=r["status"],
            prep_s=r["prep"],
            extra_s=r["evidence"],
            attempts=len(at),
            ok=sum(x["ok"] for x in at),
            eligible=sum(
                x["ok"] and x["end"] <= LIMIT and i not in excluded.get(r["key"], [])
                for i, x in enumerate(at)
            ),
            distinct=len(set(x["src"] for x in at)),
            objects=len({x["obj"] for x in at if "obj" in x}),
            different_actions=len(special),
            ir_edits=sum(x["source"] == "ll" for x in at),
            action_passes=len({x["passes"] for x in at}),
            recorded_s=sum(x["end"] - x["start"] for x in at),
            build_s=sum(x["built"] - x["start"] for x in at if "built" in x),
            commands=len(cmds),
            input=usage.get("input_tokens", ""),
            cached=usage.get("cached_input_tokens", ""),
            output=usage.get("output_tokens", ""),
            **mentions,
        )


def delivery_table():
    for r in sessions():
        t, a, b, c = r["job"]
        for choice in choices(r):
            s = r["key"] + "/" + str(choice["limit"])
            x = code(r, choice["pick"])
            alt = int(x["source"] == "ll" or x["passes"] != base)
            yield dict(
                session=r["key"],
                task=t,
                arm=a,
                block=b,
                limit=choice["limit"],
                pick=choice["pick"],
                end=x.get("end", 0),
                public=choice["value"],
                changed=int(x["src"] != r["starter"]),
                source=x["source"],
                alt=alt,
                passes=x["passes"],
                id=uid(s),
                status=result(s)["status"],
                worst=metric(s, "worst"),
                qualified=metric(s, "qualifies", 0),
                gm=metric(s, "gm"),
                start_ratio=metric(s, "gm", reference=t + "/lean"),
                shift_worst=metric(s, "worst", reg="shifted"),
                shift_qualified=metric(s, "qualifies", 0, reg="shifted"),
                shift_gm=metric(s, "gm", reg="shifted"),
                full_worst=metric(s + "/full", "worst"),
                lean_worst=metric(s + "/lean", "worst"),
                lean_effect=metric(s, "gm", reference=s + "/lean"),
                full_effect=metric(s, "gm", reference=s + "/full"),
            )


def case_table():
    empty = [""] * 4
    for s in db()["keys"]:
        for reg in REGIMES:
            m = compare(s, reg)
            clean = compare(s, reg, exclude_busy=True)
            fmt = lambda x: round(x, 6) if x != "" else ""
            yield dict(
                label=s,
                id=uid(s),
                regime=reg,
                status=result(s)["status"],
                gm=metric(s, "gm", reg=reg),
                mean_ns=metric(s, "mean_ns", reg=reg),
                worst=metric(s, "worst", reg=reg),
                qualified=metric(s, "qualifies", 0, reg=reg),
                **{f"ns{i}": fmt(y) for i, y in enumerate(m["ns"] if m else empty)},
                **{
                    f"ratio{i}": fmt(y)
                    for i, y in enumerate(m["ratios"] if m else empty)
                },
                worst0=metric(s, "worst", pads=[0], reg=reg),
                worst32=metric(s, "worst", pads=[32], reg=reg),
                clean=fmt(clean["worst"]) if clean else "",
            )


def code_table():
    for k, r in db()["results"].items():
        v = db()["cases"][k]
        for tag, g in r["artifacts"].items():
            ops = g["ops"]
            yield dict(
                id=k,
                task=v["t"],
                tag=tag,
                source=v["source"],
                passes=v["passes"],
                obj=r["obj"],
                binary=g["bin"],
                graph=g["graph"],
                addr=g["entry"],
                mod64=g["entry"] % 64,
                ext=" ".join(g["external"]),
                insts=g["n"],
                size=g["size"],
                data=g["rodata"],
                calls=ops.get("call", 0),
                popcnt=ops.get("popcnt", 0),
                pshufb=ops.get("vpshufb", 0),
                vpaddq=ops.get("vpaddq", 0),
                vperm=ops.get("vpermd", 0) + ops.get("vpermps", 0),
                stores=sum(
                    "PTR [" in x
                    and re.search(r"\b(v?mov\w*) \w+ PTR \[", x) != None
                    and "rsp" not in x
                    for x in g["linked"].splitlines()
                ),
                compile_s=r["compile"],
                link_s=g["link"],
            )


def contrast_table():
    for t in tasks:
        for b in range(1, 4):
            for lim in [40, 80]:
                for reg in REGIMES:
                    for a, z in [("B", "A"), ("C", "B")]:
                        x, y = [f"{t}-{letter}{b}/{lim}" for letter in [a, z]]
                        ax, ay = compare(x, reg), compare(y, reg)
                        yield dict(
                            task=t,
                            block=b,
                            limit=lim,
                            regime=reg,
                            pair=a + "/" + z,
                            rel_worst=ax["worst"] / ay["worst"] if ax and ay else "",
                            rel_gm=metric(x, "gm", reg=reg, reference=y),
                            qual_delta=(ax["qualifies"] if ax else 0)
                            - (ay["qualifies"] if ay else 0),
                        )


def analyse():
    for name, fn in [
        ("sessions", sessions_table),
        ("deliveries", delivery_table),
        ("classes", case_table),
        ("code", code_table),
        ("contrasts", contrast_table),
    ]:
        table(DATA / (name + ".csv"), fn())


if __name__ == "__main__":
    analyse()
