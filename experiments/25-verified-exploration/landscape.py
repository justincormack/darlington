from results25 import *


def strategy(i):
    op, s, k = U[i]
    return s + ("-select" if op in ("pre", "post") else "-arithmetic")


def performance(i, q, seed):
    return cost(i, q, seed) / min(cost(j, q, seed) for j in IDS if j != 200 and fits(j, q))


def outcomes():
    wins = set()
    for q in range(7):
        ids = [i for i in IDS[:-1] if fits(i, q)]
        sets = []
        for stage in [210, 310]:
            ratios = {i: st.median(performance(i, q, stage + b) for b in [1, 2, 3]) for i in ids}
            sets.append({i for i, v in ratios.items() if v <= 1.05})
        group = sets[0] & sets[1]
        wins.update(group)
        yield dict(
            request=q + 1,
            confirmation=sorted(sets[0]),
            reserve=sorted(sets[1]),
            competitive=sorted(group),
            indispensable=sorted(group) if len(group) == 1 and sets[0] == sets[1] else [],
            strategies=sorted({strategy(i) for i in sets[0] | sets[1]}),
        )


def order(policy, seed, q):
    rng = random.Random(seed + q * 10000)
    pool = IDS[:-1].copy()
    if policy == "random":
        rng.shuffle(pool)
    if policy == "stratified":
        rng.shuffle(pool)
        groups = {}
        for i in pool:
            groups.setdefault(strategy(i), []).append(i)
        pool = [i for row in it.zip_longest(*groups.values()) for i in row if i != None]
    if policy != "greedy":
        return pool
    rng.shuffle(pool)
    tried = []
    while pool:
        if tried:
            good = [i for i in tried if fits(i, q)]
            if good:
                best = min(good, key=lambda i: cost(i, q, seed))

                def distance(i):
                    return sum(x != y for x, y in zip(U[i], U[best])), abs(U[i][2] - U[best][2])

                pool.sort(key=distance)
        tried.append(pool.pop(0))
    return tried


def curves():
    for b, q, policy in it.product(
        [1, 2, 3], range(7), ["systematic", "random", "stratified", "greedy"]
    ):
        ids = order(policy, b + 110, q)
        for k in [1, 5, 10, 20, 50, 100]:
            i = winner([200, *ids[:k]], b, q)
            yield dict(
                block=b,
                q=q + 1,
                policy=policy,
                count=k,
                choice=i,
                train=round(performance(i, q, 110 + b), 5),
                reserve=round(performance(i, q, 310 + b), 5),
            )


def frontier(seed, q):
    ids = [i for i in IDS[:-1] if fits(i, q)]

    def dims(i):
        return cost(i, q, seed), NATIVE[i]["size"], get("resources")[i * 3 + 2][0]

    return [
        i
        for i in ids
        if not any(all(x <= y for x, y in zip(dims(j), dims(i))) and dims(j) != dims(i) for j in ids)
    ]


def summary():
    rows = list(outcomes())
    for r in rows:
        print(r["request"], len(r["competitive"]), r["indispensable"], r["strategies"])
    print("competitive", len(set().union(*(r["competitive"] for r in rows))))
    write(DATA / "space.json", dict(rows=rows, pareto=[frontier(311, q) for q in range(7)]))
    series = list(curves())
    table(DATA / "curves.csv", series)
    for p in ["systematic", "random", "stratified", "greedy"]:
        print(
            p,
            [
                round(
                    st.geometric_mean(
                        r["reserve"] for r in series if r["policy"] == p and r["count"] == k
                    ),
                    3,
                )
                for k in [1, 5, 10, 20, 50, 100]
            ],
        )


if __name__ == "__main__":
    summary()
