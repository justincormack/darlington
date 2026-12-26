"""Paired extension prompted by first assembly nomination, before reserve."""

from nominate import *

LIMIT = long - short


def origin():
    r = read(DATA / "compact-C1.json.gz")
    v = next(
        v
        for v in choices(r)
        if v["tier"] == "ok" and v["limit"] == short and not v["cold"]
    )
    assert v["pick"] == 7
    return code(r, 7)


def jobs():
    return list(zip(["rs", "s"], random.Random(295071).sample([6, 7], 2)))


def request(kind):
    action = (
        "Optimise in Rust only. Edit kernel.rs and run python3 trial.py after every change. Rust intrinsics allowed, no assembly."
        if kind == "rs"
        else "Optimise by converting this Rust to your own GNU assembly implementation of work in edit.s. Run python3 trial.py s after every change. No copying compiler output verbatim."
    )
    return f"""Independent timed continuation. Stay in this temporary folder. No delegation, internet or outside data. Deadline {LIMIT}s from launch. Check via python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'.
Start from kernel.rs. {action} The supplied proof.txt and Goal.lean are fixed and validated with each submission. Do not edit any provided files except where explicitly allowed. You may write scratch files. start.txt and start.ll show starting disassembly and IR.
Stable compaction. work(x,n,out) keeps odd u64 words in order including duplicates. Return count and wrapping sum. Unobserved output tail writable. n=0..131072, output capacity n. System V x86-64-v3, element alignment, nonnull disjoint buffers, 4KiB stack including return, no external dependencies, heap, out of bounds, mutable globals or test shortcuts. Keep direct traversal. Optimise worst time ratio across ~32k words, 50%, 4%, 96% odd and runs of 64. goal.txt gives common reference ns. Best completed eligible trial automatically nominated, including starting Rust at {origin()["score"]:.6f}. Explain briefly if time remains."""


def launch_one(job):
    kind, c = job
    os.sched_setaffinity(0, {c})
    key = "extend-" + kind
    path = DATA / (key + ".json.gz")
    assert not path.exists()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        st, cc = time.monotonic(), cpu()
        packet(d, "compact", "C", 1, c)
        z = origin()
        (d / "kernel.rs").write_text(z["src"])
        (d / "proof.txt").write_text(z["proof"])
        (d / "goal.txt").write_text(json.dumps(starter("compact")["ns"]))
        args = "rustc --edition=2021 --crate-type=lib -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 kernel.rs".split()
        run(d, *args, "--emit=llvm-ir", "-o", "start.ll")
        run(d, *args, "--emit=llvm-ir", "-Cno-prepopulate-passes", "-o", "early.ll")
        compiler.compile_ir(d, ordinary="native")
        assert digest(d, "kernel.o") == z["obj"]
        (d / "disassembly.txt").rename(d / "start.txt")
        (d / "kernel.o").unlink()
        prep = time.monotonic() - st
        r = session(d, key, request(kind), c, LIMIT, [*SOURCE.values(), "proof.txt"])
        r.update(kind=kind, prep=prep, childCPU=cpu() - cc, attempts=[])
        if (d / "attempts").exists():
            for l in (d / "attempts").read_text().splitlines():
                try:
                    r["attempts"].append(json.loads(l))
                except ValueError:
                    r["truncated"] = True
        write(path, r)
        print(key, len(r["attempts"]), flush=True)


def extension():
    for k, c in jobs():
        r = read(DATA / ("extend-" + k + ".json.gz"))
        z = origin()
        assert r["initial"]["kernel.rs"] == sha(z["src"])
        assert r["initial"]["proof.txt"] == sha(z["proof"])
        assert set(r["changed"]) <= ({"kernel.rs"} if k == "rs" else set())
        assert r["prompt"] == request(k)
        assert r["thread"] and r["status"] in [0, -9]
        assert all(
            a["kind"] == k and a["seq"] == FULL and a["proof"] == z["proof"]
            for a in r["attempts"]
        )
        pool0 = [(z["score"], 0, -1)] + [
            (a["score"], a["end"], i)
            for i, a in enumerate(r["attempts"])
            if a["ok"] and a["end"] <= LIMIT
        ]
        score, when, i = min(pool0)
        yield (
            r,
            dict(key=r["key"], limit=LIMIT, pick=i, when=when, score=score),
            (z if i < 0 else r["attempts"][i]),
        )


if __name__ == "__main__":
    if sys.argv[1] == "run":
        with pool.ProcessPoolExecutor(2) as ex:
            list(ex.map(launch_one, jobs()))
    if sys.argv[1] == "freeze":
        table(DATA / "extensions.csv", [v for r, v, z in extension()])
