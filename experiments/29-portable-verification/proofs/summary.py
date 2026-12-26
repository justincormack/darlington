"""Derive comparable per-sequence charges from raw attempts and clean checks."""

import statistics
import sys
from pathlib import Path

from study import DATA, read, session


def compare(out):
    rows = session.records(out / "observations.csv")
    for r in rows:
        k = r["key"]
        raw = read(DATA / (k + ".json.gz"))
        assert raw["usage"]
        for field in ("input_tokens", "cached_input_tokens", "output_tokens"):
            r[field] = raw["usage"][field]
        assert r["complete"]
    by = {r["key"]: r for r in rows}
    result = []
    for i in (1, 2, 3):
        for route in "IPE":
            j = f"{route}{i}"
            c, m = [by[phase + "-" + j] for phase in ("cold", "change")]

            def both(field, c=c, m=m):
                return float(c[field]) + float(m[field])

            result.append(
                {
                    "job": j,
                    "cold": float(c["complete"]),
                    "changes": float(m["complete"]),
                    "through_accept": both("complete"),
                    "through_exit": both("elapsed"),
                    "packet": both("prep"),
                    "all_in": both("elapsed") + both("prep"),
                    "selective_cpu": both("incremental_cpu"),
                    "audit_cpu": both("clean_cpu"),
                    "audit_wall": both("clean_wall"),
                    "inspect_cpu": both("inspect_cpu"),
                    "output_tokens": int(both("output_tokens")),
                }
            )
    session.table(out / "matched.csv", result)
    for route in "IPE":
        r = [a for a in result if a["job"].startswith(route)]
        print(
            route,
            "totals:",
            {k: round(sum(a[k] for a in r), 3) for k in r[0] if k != "job"},
        )
        print(
            "median:",
            {
                k: round(statistics.median(a[k] for a in r), 3)
                for k in ["cold", "changes", "through_accept", "all_in"]
            },
        )
    for phase in ["cold", "inherit", "change", ""]:
        batch = [r for r in rows if r["key"].startswith(phase)]
        print(
            phase,
            {
                k: round(sum(float(x[k]) for x in batch), 3)
                for k in [
                    "attempts",
                    "failed",
                    "accepted",
                    "incremental_cpu",
                    "clean_cpu",
                    "inspect_cpu",
                    "prep",
                    "elapsed",
                    "input_tokens",
                    "cached_input_tokens",
                    "output_tokens",
                ]
            },
        )


if __name__ == "__main__":
    compare(Path(sys.argv[1]))
