from campaign import *
from individual import cohort


def subset(key, src, ids, d):
    # A successful script alone is insufficient. Import it from a new module.
    ns = [i for i in ids if re.search(r"\bok" + NAMES[i] + r"\b", src)]
    if not ns:
        return [], 0, ""
    cs = [U[i] for i in ns]
    out = certify(d, cs, src)
    return ns, sum(r["wall"] for r in CLOCK[-2:]), out


def checked(key):
    r = read(DATA / (key + ".json.gz"))
    assert set(r["changed"]) <= {"Proof.lean"}, r["changed"]
    d = WORK / key
    d.mkdir(exist_ok=True)
    copy(d)
    proofs = []
    for j, a in enumerate(r["attempts"]):
        if a["code"] != 0 or a["elapsed"] > r["limit"]:
            continue
        ids, wall, out = subset(key, a["src"], r.get("ids", IDS[:-1]), d)
        proofs.append(dict(attempt=j, elapsed=a["elapsed"], wall=wall, ids=ids, log=out))
    write(DATA / (key + "-checked.json.gz"), proofs)
    print(key, [(round(p["elapsed"], 2), len(p["ids"])) for p in proofs], flush=True)


def series():
    results = {}
    for arm in "IT":
        ids = cohort()
        if arm == "I":
            random.Random(2525).shuffle(ids)
        d = WORK / ("match" + arm)
        d.mkdir(exist_ok=True)
        copy(d)
        library(d)
        results[arm] = dict(library=CLOCK[-1], batches=[])
        for k in [1, 5, 10, 20, 36]:
            cs = [U[i] for i in ids[:k]]
            t = time.monotonic()
            log = certify(d, cs)
            results[arm]["batches"].append(
                dict(k=k, ids=ids[:k], log=log, wall=time.monotonic() - t, clock=CLOCK[-2:])
            )
    write(DATA / "binding.json.gz", results)


def dense(b):
    rows = read(DATA / f"train{b}.json.gz")
    train = [r["wall"] for r in rows]
    for arm in "CD":
        d = WORK / f"{arm}{b}"
        d.mkdir(exist_ok=True)
        copy(d)
        library(d)
        lib = CLOCK[-1]
        known = [200]
        events = []
        for q, row in enumerate(rows):
            order = ranking(row, q)
            before = next(i for i in order if i in known)
            add = [i for i in (IDS[:-1] if arm == "C" else order[:1]) if i not in known]
            out = ""
            elapsed = 0
            if add:
                t = time.monotonic()
                out = certify(d, [U[i] for i in add])
                elapsed = time.monotonic() - t
                known += add
            events.append(
                dict(before=before, chosen=order[0], add=add, elapsed=elapsed, train=train[q], log=out)
            )
        write(DATA / f"{arm}{b}.json.gz", dict(lib=lib, events=events))
        print(arm, b, [e["chosen"] for e in events], sum(e["elapsed"] for e in events), flush=True)


if __name__ == "__main__":
    series()
    for b in range(1, 4):
        dense(b)
