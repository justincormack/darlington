"""Archive summaries, no search or timing."""

from landscape import *


def effort():
    keys = ["calibration", "proofI", "proofT"] + [f"{arm}{b}" for arm in "AB" for b in range(1, 4)]
    keys += [f"extend{arm}{b}" for arm in "ABCD" for b in range(1, 4)] + ["portfolio", "history"]
    for k in keys:
        a = get(k)
        u = a.get("usage") or {}
        yield dict(
            key=k,
            start=a["start"],
            cpu=a["cpu"],
            wall=round(a["elapsed"], 3),
            status=a["status"],
            attempts=len(a.get("attempts", [])),
            cached=u.get("cached_input_tokens", ""),
            uncached=u["input_tokens"] - u["cached_input_tokens"] if u else "",
            output=u.get("output_tokens", ""),
        )


def effects():
    for label in ["special", "split", "literal"]:
        r = get(label)
        for i in [192, 193, 196, 197]:
            for q in range(7):
                times = {
                    (v["b"], v["rep"], v["alt"]): quality(v["row"], i) for v in r["runs"] if v["q"] == q
                }
                vals = [times[b, j, 1] / times[b, j, 0] for b, j in it.product(range(1, 4), range(3))]
                yield dict(
                    change=label,
                    id=i,
                    request=q + 1,
                    size=r["graph"][i]["size"],
                    min=round(min(vals), 4),
                    median=round(st.median(vals), 4),
                    max=round(max(vals), 4),
                )


def inventory():
    for i, c in enumerate(U):
        op, s, k = c
        yield dict(
            id=i,
            name=name(c),
            op=op,
            storage=s,
            width=k,
            partition=split(c),
            strategy=strategy(i),
            definition=expr(c),
            binding=bind(c).strip(),
            entry="scan" + str(i),
            bytes=NATIVE[i]["size"],
            graph=NATIVE[i]["hash"],
            canonical=canon(i),
            slots=get("resources")[3 * i + 2][0],
        )


def accounting():
    build = read(DATA / "build.json")
    base = (
        sum(a["wall"] for a in build["clock"] if "Family.lean" not in a["command"]) + build["generation"]
    )
    for b in range(1, 4):
        for arm in "ABCD":
            key = arm + str(b)
            r = get(key)
            dense = arm != "A"
            setup = base if dense else 0
            training = sum(x["wall"] for x in get("train" + str(b))) if dense else 0
            checks = 0
            session_time = 0
            if arm == "A":
                training = sum(
                    row["wall"]
                    for p in DATA.glob(key + "-*-native.json.gz")
                    for row in get(p.name[:-8])["rows"][str(b + 110)]
                )
            if arm in "AB":
                session_time = r["elapsed"]
                if arm == "B":
                    checks = sum(p["wall"] for p in get(key + "-checked"))
            else:
                checks = r["lib"]["wall"] + sum(e["elapsed"] for e in r["events"])
            reuse = setup + training + checks + session_time
            # Elapsed investigator windows in protocol. A and B have different clocks.
            authoring = 0 if arm == "A" else 108 if arm == "B" else 179
            yield dict(
                block=b,
                arm=arm,
                build=round(setup, 3),
                training=round(training, 3),
                externalOrFamily=round(checks, 3),
                session=round(session_time, 3),
                recurring=round(reuse, 3),
                setupWindow=authoring,
                withSetup=round(reuse + authoring, 3),
                afterRegistration=round(reuse + (235 if dense else 0), 3),
            )


def main():
    for file, func in [
        ("effort", effort),
        ("lowering", effects),
        ("manifest", inventory),
        ("accounts", accounting),
    ]:
        table(DATA / (file + ".csv"), func())


if __name__ == "__main__":
    main()
