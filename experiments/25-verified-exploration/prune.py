from results25 import *


def test():
    d = WORK / "all"
    rows = []
    for s in [0, 1]:
        # Replay fixed canonical order, checking the native resource limit independently.
        t = time.monotonic()
        forecast = [i for i in IDS[:-1] if U[i][1] == "full"]
        rule = time.monotonic() - t
        for method, seq in [
            ("unpruned", IDS[:-1]),
            ("ranked", forecast + [i for i in IDS[:-1] if i not in forecast]),
            ("filtered", forecast),
        ]:
            instr = "".join(f"{i} 389 12289 1 1 {s} 1\n" for i in seq)
            ok = run(d, "./probe", stdin=instr)
            slots = [list(map(int, line.split())) for line in ok.splitlines()]
            accepted = [line[3] for line in slots if line[0] <= 12289]
            row = timed(d, [*accepted, 200], [(12289, 1, 1, s, 4)], 389, 7)
            rows.append(
                dict(
                    method=method,
                    spare=s,
                    rule=0 if method == "unpruned" else rule,
                    slots=slots,
                    check=CLOCK[-2]["wall"],
                    row=row,
                )
            )
    write(DATA / "rule.json.gz", rows)


if __name__ == "__main__":
    test()
