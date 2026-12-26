"""Reconstruct selection from the process archive and check the independent splits."""

from summarise import *


def measured(k, p, label, seeds):
    h = builds_for(k)[idp(p) + "-0"]["graph"]["binary"]
    return [observed[k, label, h, s] for s in seeds]


def check_dev(k, p, confirm=False):
    label, seeds = ("confirm", [449, 457, 463]) if confirm else ("search", [421, 431])
    return ratios(measured(k, p, label, seeds), measured(k, FULL, label, seeds))


def verify():
    audit()
    for r in raw:
        k = r["case"]
        assert r["status"] == 0
        v = vec(CASES[k]["task"])
        values = defaultdict(list)
        for row in r["rows"]:
            if v or row[1]:
                values[row[0]].append(row[2] / row[3] if v else row[2])
        assert [st.median(values[i]) for i in sorted(values)] == r["ns"]
    pols = read(D / "candidates.json.gz")
    assert all(k in DEV for k in DONORS)
    orders = read(D / "deletions.json.gz")
    for order in orders:
        assert len(order) == 20
        for t in order:
            assert t["policy"] == without(set(t["deleted"]))
            assert check_dev(t["case"], t["policy"]) == t["ratios"]
            assert t["accepted"] == (max(t["ratios"]) <= 1.05)
            if t["accepted"]:
                assert compliant(t["case"], t["policy"])
    dec = read(D / "decisions.json")
    for confirm in [False, True]:
        stage = "confirm" if confirm else "sweep"
        expected = dec["confirm"] if confirm else read(D / "shortlist.json")
        for k in DEV:
            names = (
                set(pols)
                if not confirm
                else {
                    q
                    for scope, keys in groups().items()
                    if k in keys
                    for q in dec["finalists"][scope]
                }
            )
            assert routes[k][stage] == {
                idp(pols[n]): check_dev(k, pols[n], confirm) for n in names
            }
        for group, ks in groups().items():
            entries = []
            for n, p in pols.items():
                worst_case = max(max(routes[k][stage].get(idp(p), [999])) for k in ks)
                if worst_case <= 1.05 and (p == FULL or count(p) < count(FULL)):
                    assert all(compliant(k, p) for k in ks)
                    entries.append([count(p), worst_case, n])
            entries.sort()
            assert entries == expected[group]
            if confirm:
                assert (
                    next(n for _, _, n in entries if n in dec["finalists"][group])
                    == DSET[group]
                )
            else:
                assert dec["finalists"][group] == [
                    n for _, _, n in entries if n != "full"
                ][:2] + ["full"]
    for k, r in routes.items():
        if not r["admit"]["ok"]:
            assert k in read(D / "excluded.json")
        for a in r["tested"]["assignment"].values():
            x, y = [builds_for(k)[idp(POL[a]) + "-" + str(p)] for p in PADS]
            assert (
                x["obj"] == y["obj"]
                and (y["graph"]["entry"] - x["graph"]["entry"]) % 64 == 32
            )
    print("recomputed orders, selections, paired placements and all process medians")


if __name__ == "__main__":
    verify()
