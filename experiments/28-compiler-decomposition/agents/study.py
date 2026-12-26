"""28.6 launch script. Use only for new, independent trials in a clean worktree."""

from common import *

LIMIT = 80


def plan():
    rng = random.Random(28286)
    out = []
    for b in range(1, 4):
        jobs = [(t, a, b) for t in tasks for a in "ABC"]
        rng.shuffle(jobs)
        for i in range(0, len(jobs), 2):
            out.append(
                [(*j, c) for j, c in zip(jobs[i : i + 2], rng.sample([6, 7], 2))]
            )
    return out


def key(t, a, b, c):
    return f"{t}-{a}{b}"


def prompt(t, a):
    contract = {
        "compact": """Stable compaction plus sum. work(x: readonly u64*, n: usize, out: u64*) returns count and wrapping sum, two u64. Keep words with low bit 1 in order including duplicates in out prefix. Tail slots may be overwritten. n=0..131072, out capacity n. About 32k words, four classes: 50%,4%,96% odd and runs of 64 odd/64 even. Keep the direct single input traversal with no index or classifier choosing between algorithms. Unroll, grouped SIMD and other local improvements allowed.""",
        "bitmap": """Bitmap counts. work(x: readonly u64*, n: usize, q: readonly u32*, m: usize, out: u32*, scratch: u32*) returns void. For j<m write count of bits set in x in half-open bit range [q[2*j],q[2*j+1]) into out[j]. Little-endian bit numbering, n=0..8192 words, m=0..8192 queries, endpoints ordered inside [0,64*n]. Input may contain repeated, empty, overlapping, unaligned ranges. Output capacity m. About 1024 queries on 2048 words. Four classes: random long, short, word-aligned and repeated. Each query must remain an independent word scan with partial ends. No shared index, scratch or reuse across queries. SIMD and other local improvements within each scan allowed.""",
    }[t]
    access = "Edit kernel.rs only and own scratch files. Rust core intrinsics allowed. Submit with python3 trial.py after every edit."
    if a in "BC":
        access += " Read-only pass evidence from the starter available in early.ll, notes.txt, trace.txt, changes.ll and delta.txt."
    if a == "C":
        access += """ You may ALSO supply an explicit LLVM pipeline to python3 trial.py rs 'PASSES' or write edit.ll and use python3 trial.py ll 'PASSES'. PASSES is LLVM opt syntax limited to 12 named pass occurrences plus scopes, lowercase letters/digits/hyphens, parentheses and commas only. No pipeline aliases, external passes, or generated IR replay. For LLVM edits start from early.ll or independently write your own IR. Final or later IR cannot be copied into submissions. You can use $B/opt --print-passes."""
    return f"""Independent timed Rust optimisation study. Only use this temporary folder and supplied tools, no outside data, network or delegation. Budget {LIMIT}s from launch including tool calls. Check python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'. Early checkpoint 40s. Submit promptly. Recover or beat the full compiler's performance using a reduced pipeline. Minimise worst class time ratio vs full across four classes, aiming for every ratio <=1.05. Best eligible completed trial at each deadline automatically nominated with lean starter fallback.
{contract}
Keep ABI and contract exactly. Linux System V x86-64-v3, element alignment only, non-null disjoint pointers, at most 4KiB stack. No out of bounds, stronger assumptions, global state, heap, panic paths, external dependencies, assembly, test or seed shortcuts. Calls to memcpy/memmove/memset permitted. {access}
Default trial compiles current kernel.rs using Rust release frontend without standard LLVM optimisation, then LLVM 23 opt -passes='{base}' and llc -O3. Trial reports ns by class and geomean. See goal.txt, start-full.ll / start-lean.ll and corresponding .txt disassemblies. Latest generated final.ll and disassembly.txt available after each trial. No separate compiler commands or accessing intermediate compiler inputs apart from authorised evidence. Do not edit supplied tools or caller. Briefly explain decisions if time remains."""


def evidence(d, t):
    begin = time.monotonic()
    b = tools(d)
    run(d, b / "llvm-dis", "input.bc", "-o", "early.ll")
    passes = "loop-unroll,loop-vectorize,inline"
    cmd = [
        str(b / "opt"),
        "-mcpu=x86-64-v3",
        "-passes=" + full,
        "-disable-output",
        "input.bc",
    ]
    for f, extra in [
        ("trace.txt", ["-debug-pass-manager"]),
        ("changes.ll", ["-print-before=" + passes, "-print-after=" + passes]),
    ]:
        r = subprocess.run(
            cmd + extra, cwd=d, text=True, capture_output=True, check=True
        )
        (d / f).write_text(r.stderr)
    import difflib

    blocks = (d / "changes.ll").read_text().split("; *** IR Dump ")[1:]
    text = ""
    for i in range(0, len(blocks), 2):
        left, right = blocks[i : i + 2]
        text += "".join(
            difflib.unified_diff(left.splitlines(True), right.splitlines(True), n=1)
        )
    (d / "delta.txt").write_text(text)
    note = (
        "Compact: LoopUnrollPass in the full pipeline expands the direct conditional loop fourfold and emits an epilogue. Lean left the main loop scalar without unrolling."
        if t == "compact"
        else "Bitmap: full inlines count then LoopVectorizePass introduces vector ctpop operations into its word loop. Compare this with the scalar helper left by lean. Check the small and full range tradeoff."
    )
    (d / "notes.txt").write_text(
        note
        + " trace.txt records full, changes.ll before/after selected passes, delta.txt diffs."
    )
    return time.monotonic() - begin


def packet(d, t, a, b, cpu):
    start = time.time()
    prep(d, t)
    seed = 140 + b
    (d / "job").write_text(json.dumps([a, seed]))
    controls = {}
    for n, seq in [("full", full), ("lean", base)]:
        cmds = compile_ir(d, "rs", seq)
        link(d)
        validate(d, seed)
        rows = sample(d, seed, 5)
        controls[n] = dict(
            cmds=cmds,
            rows=rows,
            ns=times(rows),
            binary=sha((d / "program").read_bytes()),
            obj=sha((d / "kernel.o").read_bytes()),
        )
        shutil.copy(d / "final.ll", d / f"start-{n}.ll")
        shutil.copy(d / "disassembly.txt", d / f"start-{n}.txt")
    prepcost = evidence(d, t) if a in "BC" else 0
    if (DATA / "goals.json").exists():
        controls = read(DATA / "goals.json")[t + str(b)]
    (d / "goal.txt").write_text(json.dumps({k: x["ns"] for k, x in controls.items()}))
    for f in [
        "input.bc",
        "kernel.o",
        "final.bc",
        "final.ll",
        "program",
        "disassembly.txt",
        "pad.s",
    ]:
        (d / f).unlink()
    return dict(
        starter=(d / "kernel.rs").read_text(),
        controls=controls,
        prep=time.time() - start,
        evidence=prepcost,
    )


def launch(job):
    t, a, b, cpu = job
    os.sched_setaffinity(0, {cpu})
    out = DATA / (key(*job) + ".json.gz")
    if out.exists():
        return
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        setup = packet(d, *job)
        r = session(d, key(*job), prompt(t, a), cpu, LIMIT, ["kernel.rs", "edit.ll"])
        r.update(job=job, attempts=[], **setup)
        log = d / "attempts"
        if log.exists():
            for line in log.read_text().splitlines():
                try:
                    r["attempts"].append(json.loads(line))
                except ValueError:
                    r["truncated"] = True
        write(out, r)
        print(
            r["key"],
            r["status"],
            round(r["elapsed"]),
            len(r["attempts"]),
            sum(z["ok"] for z in r["attempts"]),
            r["changed"],
            flush=True,
        )
        if not r["thread"] or r["status"] not in (0, -9):
            raise RuntimeError(r["key"])


def manifest():
    inputs = (
        list(ROOT / f for f in ["common.py", "trial.py", "study.py", "protocol.md"])
        + [
            OLD / f
            for f in [
                "bench27.py",
                "abi.s",
                "driver.c",
                "bitmap/start.rs",
                "compact/start.rs",
            ]
        ]
        + [EXP / "23-property-discovery/session.py"]
    )
    b = tools(ROOT)
    return dict(
        jobs=plan(),
        limit=LIMIT,
        hashes={str(f.relative_to(EXP)): sha(f.read_bytes()) for f in inputs},
        prompts={t + a: prompt(t, a) for t in tasks for a in "ABC"},
        versions=[
            run(ROOT, *cmd)
            for cmd in [
                ("rustc", "-vV"),
                (b / "opt", "--version"),
                (b / "llc", "--version"),
                ("cc", "--version"),
                ("codex", "--version"),
            ]
        ],
    )


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        goals = {}
        for t in tasks:
            for i in range(1, 4):
                with tempfile.TemporaryDirectory() as tmp:
                    goals[t + str(i)] = packet(Path(tmp), t, "A", i, 6)["controls"]
        write(DATA / "goals.json", goals)
        write(DATA / "manifest.json", manifest())
        for t in tasks:
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                setup = packet(d, t, "C", 1, 6)
                write(
                    DATA / (t + "-evidence.json.gz"),
                    {
                        f: (d / f).read_text()
                        for f in [
                            "early.ll",
                            "trace.txt",
                            "notes.txt",
                            "changes.ll",
                            "delta.txt",
                            "start-full.ll",
                            "start-lean.ll",
                            "start-full.txt",
                            "start-lean.txt",
                        ]
                    },
                )
    if sys.argv[1] == "launch":
        assert json.loads(json.dumps(manifest())) == read(DATA / "manifest.json")
        for i, jobs in enumerate(plan()):
            print(time.strftime("%T"), i, jobs, flush=True)
            with cf.ThreadPoolExecutor(2) as pool:
                list(pool.map(launch, jobs))
