"""Read archived transcripts and sealed evaluations. No native timings here."""

from evaluation import *
from functools import lru_cache


@lru_cache(None)
def get(key):
    return read(DATA / (key + ".json.gz"))


def stream(seed):
    return get(f"train{seed - 110}" if seed < 200 else f"sweep{seed}")


def canon(i):
    return next(j for j in IDS if NATIVE[j]["hash"] == NATIVE[i]["hash"])


PILOT_IDS = sorted({canon(U.index(c)) for c in CS + ADDED})


def fits(i, q):
    if isinstance(i, int):
        return allowed(i, q)
    a = get(i + "-native")
    if q == 4:
        return a["slots"][-1][0] <= 8193
    if q == 5:
        return a["graph"]["size"] <= 2970
    return True


@lru_cache(None)
def cost(i, q, seed):
    if isinstance(i, int):
        return quality(stream(seed)[q], i)
    return quality(get(i + "-native")["rows"][str(seed)][q], 1, 0)


def reference(b, q):
    return min(cost(i, q, 310 + b) for i in [200, *PILOT_IDS, f"cal{b}"] if fits(i, q))


def ready(arm, b, t, q):
    key = f"{arm}{b}"
    have = {200: 0}
    r = get(key)
    if arm == "A":
        for j, a in enumerate(r["attempts"]):
            n = f"{key}-{j}"
            if not a.get("proved") or not (DATA / (n + "-native.json.gz")).exists():
                continue
            have[n] = a["end"] - r["start"] / 1e9
    elif arm == "B":
        for a in get(key + "-checked"):
            for i in a["ids"]:
                have.setdefault(i, 30 + a["elapsed"] + a["wall"])
    else:
        elapsed = 30 + r["lib"]["wall"]
        for j, e in enumerate(r["events"][: q + 1]):
            elapsed = max(elapsed, DEAD[j - 1] if j else 0) + e["elapsed"]
            for i in e["add"]:
                have[i] = elapsed
    return {i: v for i, v in have.items() if v <= t}


def winner(choices, b, q):
    return min((i for i in choices if fits(i, q)), key=lambda i: cost(i, q, 110 + b))


def evaluate():
    for b in range(1, 4):
        for arm in "ABCD":
            total = 0
            for q, t in enumerate(DEAD):
                start = DEAD[q - 1] if q else 0
                before = winner(ready(arm, b, start, q - 1), b, q)
                portfolio = ready(arm, b, t, q)
                i = winner(portfolio, b, q)
                ref = reference(b, q)
                ratio = cost(i, q, b + 310) / ref
                total += ratio <= 1.05
                r = get(arm + str(b))
                if arm in "CD":
                    elapsed = sum(
                        x["wall"]
                        for x in read(DATA / "build.json")["clock"]
                        if "Family.lean" not in x["command"]
                    )
                    elapsed += r["lib"]["wall"] + sum(
                        x["elapsed"] + x["train"] for x in r["events"][: q + 1]
                    )
                else:
                    elapsed = min(t, r["elapsed"] + (30 if arm == "B" else 0))
                yield dict(
                    block=b,
                    arm=arm,
                    request=q + 1,
                    before=before,
                    chosen=i,
                    portfolio=len(portfolio),
                    deadline=t,
                    elapsed=round(elapsed, 3),
                    ready=round(portfolio[i], 3),
                    train=round(cost(i, q, b + 110), 4),
                    reserve=round(cost(i, q, b + 310), 4),
                    ref=round(ref, 4),
                    ratio=round(ratio, 4),
                    competitive=int(ratio <= 1.05),
                    total=total,
                    chargedDeadline=t if ratio > 1.05 else max(start, round(portfolio[i], 3)),
                )


def summarize():
    rows = list(evaluate())
    table(DATA / "delivery.csv", rows)
    for arm in "ABCD":
        for b in range(1, 4):
            group = [r for r in rows if r["block"] == b and r["arm"] == arm]
            print(
                arm,
                b,
                group[-1]["total"],
                group[-1]["elapsed"],
                *(f"{r['chosen']}={r['ratio']}" for r in group),
            )


if __name__ == "__main__":
    summarize()
