"""Trace high-impact mechanisms, including the h2 replay failure. No pipeline selection."""

from hold import *


def facts(ir, fn):
    text = re.search(r"^define .*?@" + fn + r"\(.*?^}", ir, re.M | re.S)
    if not text:
        return {}
    body = text[0].split("define ")[-1]
    calls = [l for l in body.splitlines() if "call " in l]
    return dict(
        lines=len(body.splitlines()),
        ir=sha(body),
        loads=body.count(" load "),
        stores=body.count(" store "),
        calls=len(calls),
        nonllvm=sum("@llvm." not in x for x in calls),
        vector=len(re.findall(r"<\d+ x ", body)),
        ctpop=body.count("@llvm.ctpop"),
    )


def trace(k, passname):
    d = root(k)
    fn = "work" if vec(CASES[k]["task"]) else "worker"
    rec = dict(case=k, passname=passname)
    log = []
    prep = read(d / "prep.json")
    args = next(c["argv"] for c in prep["cmd"] if "original.o" in c["argv"])
    trace = cmd(
        d,
        args[:-1]
        + [
            "traced.o",
            "-Cllvm-args=-print-before-all",
            "-Cllvm-args=-filter-print-funcs=" + fn,
        ],
        log,
        err=True,
    )
    rec["rustc"] = [l for l in trace.splitlines() if "*** IR Dump Before" in l]
    rec["rustSame"] = digest(d / "traced.o") == digest(d / "original.o")
    rec["backend"] = cmd(
        d,
        LLC + ["-debug-pass=Executions", "B.bc", "-o", "traced-back.o"],
        log,
        err=True,
    ).splitlines()
    rec["backSame"] = digest(d / "traced-back.o") == build(k, "rustB")["obj"]
    for stage, p in [("A", d / "A.bc"), ("B", loc(k, FULL) / "B.bc")]:
        rec[stage] = facts(cmd(d, OPT + ["-S", p, "-o", "-"]), fn)
    out = cmd(
        d,
        OPT
        + [
            "-passes=" + FULL,
            "-filter-print-funcs=" + fn,
            "-print-before=" + passname,
            "-print-after=" + passname,
            "-print-module-scope",
            "-disable-output",
            "A.bc",
        ],
        log,
        err=True,
    )
    pieces = re.split(r"^; \*\*\* IR Dump (Before|After) .*? \*\*\*\n", out, flags=re.M)
    assert len(pieces) == 5, (k, len(pieces))
    for stage, raw in zip(pieces[1::2], pieces[2::2]):
        dst = W / "traces" / k / stage
        dst.mkdir(parents=True, exist_ok=True)
        (dst / "input.ll").write_text(raw)
        result = rec[stage] = dict(raw=raw, facts=facts(raw, fn))
        try:
            cmd(dst, OPT + ["-passes=verify", "input.ll", "-o", "selected.bc"], log)
            cmd(
                dst,
                LLC + ["-verify-machineinstrs", "selected.bc", "-o", "kernel.o"],
                log,
            )
            result["object"] = digest(dst / "kernel.o")
            result["graph"] = link(k, dst, 0, log)
        except (ValueError, AssertionError, KeyError) as e:
            result["error"] = repr(e)
    if all("graph" in rec[x] for x in ("Before", "After")):
        for seed in [471, 479, 487]:
            for s in ["After", "Before"] if seed == 479 else ["Before", "After"]:
                rec[s].setdefault("samples", []).append(
                    sample(k, W / "traces" / k / s, seed, 7)
                )
    rec["cmd"] = log
    write(D / "traces" / (k + ".json.gz"), rec)
    print(
        k,
        passname,
        rec["rustSame"],
        rec["backSame"],
        [rec[s].get("error", "ok")[:85] for s in ("Before", "After")],
        flush=True,
    )


def diagnose():
    k = "h2"
    start = FULL.index("require<globals-aa>")
    end = FULL.index("deadargelim")
    tests = [FULL, "default<O3>"] + [
        FULL[:start] + x + "," + FULL[end:]
        for x in ("inliner-wrapper", "inliner-wrapper-no-mandatory-first")
    ]
    rows = []
    for p in tests:
        b = build(k, p)
        d = loc(k, p)
        result = cmd(
            d,
            OPT
            + [
                "-passes=" + p,
                "-filter-print-funcs=worker",
                "-print-after=inline",
                "-print-module-scope",
                "-disable-output",
                root(k) / "A.bc",
            ],
            err=True,
        )
        rows.append(
            dict(
                id=idp(p),
                inline=facts(result, "worker"),
                graph=b["graph"]["hash"],
                size=b["graph"]["size"],
                ir=b["ir"],
                inliner=[x for x in b["passes"] if x.startswith("ModuleInliner")],
                remarks=[x for x in b["remarks"] if "worker" in x][-10:],
            )
        )
    write(D / "replay-h2.json", rows)


if __name__ == "__main__":
    os.sched_setaffinity(0, {0})
    for k, p in [
        ("b0", "loop-vectorize"),
        ("b1", "inline"),
        ("c0", "loop-unroll"),
        ("c3", "inline"),
        ("h0", "inline"),
        ("g0", "slp-vectorizer"),
        ("g2", "loop-vectorize"),
    ]:
        trace(k, p)
    diagnose()
