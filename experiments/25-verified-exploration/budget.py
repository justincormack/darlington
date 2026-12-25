"""Sensitivity to charging measured setup windows. Keep training order fixed."""

from evidence import *


def limits():
    for b in range(1, 4):
        for arm in "ABCD":
            key = arm + str(b)
            for policy in ["marginal", "authoring", "pilot"]:
                debit = (
                    0
                    if policy == "marginal" or arm == "A"
                    else 235
                    if policy == "pilot"
                    else 108
                    if arm == "B"
                    else 179
                )
                for q, t in [(0, 70), *enumerate(DEAD)]:
                    if arm in "CD":
                        # Apply the setup debit only once, carry forward deferred checks.
                        r = get(key)
                        clock = debit + 30 + r["lib"]["wall"]
                        have = {200: 0}
                        for j, e in enumerate(r["events"][: q + 1]):
                            clock = max(clock, DEAD[j - 1] if j else 0) + e["elapsed"]
                            if clock <= t:
                                for i in e["add"]:
                                    have[i] = clock
                    else:
                        have = ready(arm, b, t - debit, q)
                        have[200] = 0
                    i = winner(have, b, q)
                    yield dict(
                        policy=policy,
                        block=b,
                        arm=arm,
                        request=q + 1,
                        deadline=t,
                        debit=debit,
                        certified=len(have) - 1,
                        chosen=i,
                        competitive=int(cost(i, q, 310 + b) <= 1.05 * reference(b, q)),
                    )


def equal_count():
    for b, q in it.product(range(1, 4), range(7)):
        # Match the distinct graphs in A's checked portfolio. No assumption that
        # another session could reproduce their proofs on this budget.
        pool = ready("A", b, DEAD[q], q)
        count = len({get(k + "-native")["graph"]["hash"] for k in pool if k != 200})
        r = get(f"A{b}")
        tested = len(
            {a["src"] for a in r["attempts"] if a.get("raw") and a["end"] - r["start"] / 1e9 <= DEAD[q]}
        )
        for policy in ["A", "systematic", "stratified", "tested-systematic", "tested-stratified"]:
            if policy.startswith("tested-"):
                count = tested
            have = (
                pool
                if policy == "A"
                else [200, *order(policy.removeprefix("tested-"), b + 110, q)[:count]]
            )
            i = winner(have, b, q)
            yield dict(
                block=b,
                request=q + 1,
                count=count,
                policy=policy,
                chosen=i,
                ratio=round(cost(i, q, 310 + b) / reference(b, q), 5),
            )


if __name__ == "__main__":
    rows = list(limits())
    table(DATA / "budgets.csv", rows)
    counts = list(equal_count())
    table(DATA / "equal.csv", counts)
    for arm in "ABCD":
        print(
            arm,
            [
                sum(
                    r["competitive"]
                    for r in rows
                    if r["deadline"] > 70 and r["arm"] == arm and r["policy"] == p
                )
                for p in ["marginal", "authoring", "pilot"]
            ],
        )
    for p in ["A", "systematic", "stratified", "tested-systematic", "tested-stratified"]:
        print(p, sum(r["ratio"] <= 1.05 for r in counts if r["policy"] == p))
