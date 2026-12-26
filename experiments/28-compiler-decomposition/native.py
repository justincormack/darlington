"""Keep the caller objects fixed while replacing one codegen unit."""

from corpus import *
import bench27
import resource

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
TRIPLE = "x86_64-unknown-linux-gnu"
TARGET = "x86-64-v3"
RUST = [
    "rustc",
    "--edition=2021",
    "-Ctarget-cpu=" + TARGET,
    "-Copt-level=3",
    "-Ccodegen-units=1",
    "-Cpanic=abort",
    "-Cdebug-assertions=off",
    "-Coverflow-checks=off",
    "-Clto=off",
    "-Awarnings",
]
OPT = [str(B / "opt"), "-mtriple=" + TRIPLE, "-mcpu=" + TARGET]
LLC = [
    str(B / "llc"),
    "-O3",
    "-filetype=obj",
    "-relocation-model=pic",
    "-function-sections",
    "-data-sections",
    "-mcpu=" + TARGET,
]


def cmd(d, args, log=None, timeout=25, err=False):
    start = time.time()

    def cpu():
        x = resource.getrusage(resource.RUSAGE_CHILDREN)
        return x.ru_stime + x.ru_utime

    c = cpu()
    p = sp.run(args, cwd=d, capture_output=True, text=True, timeout=timeout)
    if log is not None:
        log.append(
            dict(
                argv=list(map(str, args)),
                start=start,
                wall=time.time() - start,
                cpu=cpu() - c,
                status=p.returncode,
            )
        )
    if p.returncode:
        raise ValueError(
            str(args[0])
            + " status "
            + str(p.returncode)
            + " "
            + p.stderr[:700]
            + p.stderr[-240:]
        )
    return p.stderr if err else p.stdout


def vec(t):
    return t in ("compact", "bitmap")


def root(k):
    return W / "cases" / k


def digest(path):
    return sha(path.read_bytes())


def caller(k, d, t, log):
    if vec(t):
        s = (V / "driver.c").read_text()
        s = s.replace(
            "int rounds=atoi(argv[1]);",
            """int rounds=atoi(argv[1]);
        if(rounds<0){
            for(int i=0;i< -rounds;i++){
#ifdef COMPACT
                trial(1,0,1009+seed%29,0,i%2,64,seed+37*i);
#else
                trial(1,0,4096+seed%17,5,i%2,64,seed+37*i);
#endif
            }return 0;
        }""",
        )
        (d / "driver.c").write_text(s)
        shutil.copy(V / "abi.s", d)
        cmd(
            d,
            [
                "cc",
                "-O3",
                "-march=" + TARGET,
                "-D" + t.upper(),
                "-c",
                "driver.c",
                "-o",
                "driver.o",
            ],
            log,
        )
        cmd(d, ["cc", "-c", "abi.s", "-o", "abi.o"], log)
    else:
        b = (L / "bench.rs").read_text().replace("engine::phases(&x)", "(0,0)")
        b = b.replace("65536, 1, 128, 4096", "512, 128, 64, 262144").replace(
            "0xfc000000, 0", "0xfff00000, 0"
        )
        for probe in [False, True]:
            dest = d / ("probe" if probe else "timer")
            dest.mkdir(exist_ok=True)
            (dest / "bench.rs").write_text(b)
            shutil.copy(L / "meter.rs", dest)
            shutil.copy(d / "libengine.rlib", dest)
            cmd(
                dest,
                RUST
                + [
                    "--cfg",
                    t,
                    "--extern",
                    "engine=libengine.rlib",
                    "-Clinker=" + str(ROOT / "capture.py"),
                    "bench.rs",
                ]
                + (["--cfg", "probe"] if probe else []),
                log,
            )


def prepare(k):
    d = root(k)
    d.mkdir(parents=True, exist_ok=True)
    x = CASES[k]
    t = x["task"]
    log = []
    r = dict(cmd=log)
    if x["lang"] == "rs":
        if vec(t):
            (d / "kernel.rs").write_text(x["src"])
            cc = RUST + ["--crate-type=lib", "kernel.rs"]
        else:
            (d / "candidate.rs").write_text(x["src"])
            shutil.copy(L / "engine.rs", d)
            cc = RUST + ["--crate-type=rlib", "--cfg", t, "engine.rs"]
            cmd(d, cc, log)
        cmd(d, cc + ["--emit=obj", "-o", "original.o"], log)
        cmd(d, cc + ["--emit=llvm-bc", "-o", "B.bc"], log)
        cmd(d, cc + ["--emit=llvm-bc", "-Cno-prepopulate-passes", "-o", "A.bc"], log)
    elif x["lang"] == "ll":
        (d / "kernel.ll").write_text(x["src"])
        cmd(d, bench27.command("ll")[:-1] + ["original.o"], log)
        dl = cmd(
            W, OPT + ["-S", "-passes=verify", str(root(k[0] + "0") / "A.bc"), "-o", "-"]
        )
        header = "\n".join(l for l in dl.splitlines() if l.startswith("target "))
        (d / "input.ll").write_text(header + "\n" + x["src"])
        cmd(d, OPT + ["-passes=verify", "input.ll", "-o", "A.bc"], log)
    else:
        (d / "kernel.s").write_text(x["src"])
        cmd(d, ["cc", "-march=" + TARGET, "-c", "kernel.s", "-o", "original.o"], log)
    caller(k, d, t, log)
    r["hash"] = {
        str(p.relative_to(d)): digest(p)
        for p in d.rglob("*")
        if p.name in ("original.o", "A.bc", "B.bc", "driver.o", "abi.o", "link.json")
        or p.name.startswith("saved-")
    }
    if not vec(t):
        r["link"] = {a: read(d / a / "link.json") for a in ["probe", "timer"]}
    write(d / "prep.json", r)
    return r


def link(k, d, pad, log, checking=True):
    base = root(k)
    t = CASES[k]["task"]
    if vec(t):
        for name in ["driver.o", "abi.o"]:
            shutil.copy(base / name, d)
        (d / "pad.s").write_text(
            f'.text\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n'
        )
        cmd(
            d,
            [
                "cc",
                "-no-pie",
                "pad.s",
                "kernel.o",
                "driver.o",
                "abi.o",
                "-o",
                "program",
            ],
            log,
        )
        if checking:
            cmd(d, ["./program", "check", "401"], log)
        # The old campaign sets affinity on import. Restore this run's pinned core.
        aff = os.sched_getaffinity(0)
        from fingerprint27 import fingerprint

        os.sched_setaffinity(0, aff)
        g = fingerprint(d)
        return dict(
            binary=g["bin"],
            hash=g["graph"],
            entry=g["entry"],
            size=g["size"],
            ops=g["ops"],
            external=g["external"],
            data=g["rodata"],
        )
    extra = []
    if pad:
        (d / "pad.s").write_text(
            f'.section .text.labpad,"ax",@progbits\n.globl labpad\nlabpad:\n.space {pad},0x90\n.section .note.GNU-stack,"",@progbits\n'
        )
        (d / "order").write_text("labpad\n")
        cmd(d, ["as", "pad.s", "-o", "pad.o"], log)
        extra = ["pad.o", "-Wl,--undefined=labpad,--symbol-ordering-file=order"]
    for a in ["timer", "probe"] if checking else ["timer"]:
        folder = base / a
        args = [
            str(folder / q) if q.startswith("saved-") else q
            for q in read(folder / "link.json")
        ]
        if a == "probe":
            args[args.index("-o") + 1] = "probe"
        cmd(d, args + extra, log)
    from linked import graph

    r = graph(d)
    r.update(entry=r.pop("root"), size=r.pop("bytes"), binary=digest(d / "bench"))
    if checking:
        cmd(d, ["./bench"], log)
        r["probeBinary"] = digest(d / "probe")
        r["peak"] = [
            int(l.split()[1])
            for l in cmd(
                d, ["./probe", "401", "1", "1", "0", "1", "2", "3", "4"], log
            ).splitlines()
        ]
    return r


def busy():
    cpu = min(os.sched_getaffinity(0))
    v = list(
        map(int, Path("/proc/stat").read_text().splitlines()[cpu + 9].split()[1:9])
    )
    return sum(v) - sum(v[3:5])


def sample(k, d, seed, rounds, shift=False):
    t = CASES[k]["task"]
    args = (
        ["./program", str(-rounds if shift else rounds), str(seed)]
        if vec(t)
        else [
            "./bench",
            str(seed),
            str(rounds),
            "1",
            *(["4"] if shift else [str((i + seed) % 4) for i in range(4)]),
        ]
    )
    log = []
    b = busy()
    raw = cmd(d, args, log)
    rows = [list(map(int, x.split())) for x in raw.splitlines()]
    ns = []
    for j in [4] if shift else range(4):
        vs = (
            [r[2] / r[3] for r in rows if shift or r[0] == j]
            if vec(t)
            else [r[2] for r in rows if r[0] == j and r[1]]
        )
        assert len(vs) == rounds
        ns.append(st.median(vs))
    return dict(seed=seed, ns=ns, rows=rows, busy=busy() - b, **log[0])


def expansion(k):
    return cmd(
        root(k),
        OPT
        + ["-passes=default<O3>", "-print-pipeline-passes", "-disable-output", "A.bc"],
    ).strip()


def compile_to(k, d, policy):
    d.mkdir(parents=True, exist_ok=True)
    base = root(k)
    log = []
    r = dict(cmd=log)
    if policy == "ordinary":
        shutil.copy(base / "original.o", d / "kernel.o")
    else:
        if policy == "rustB":
            shutil.copy(base / "B.bc", d / "B.bc")
        else:
            trace = cmd(
                d,
                OPT
                + [
                    "-debug-pass-manager",
                    "-pass-remarks=vector|unroll|inline",
                    "-passes=" + policy,
                    str(base / "A.bc"),
                    "-o",
                    "B.bc",
                ],
                log,
                err=True,
            )
            r["passes"] = [
                l.removeprefix("Running pass: ")
                for l in trace.splitlines()
                if l.startswith("Running pass: ")
            ]
            r["remarks"] = [l for l in trace.splitlines() if "remark:" in l]
        cmd(d, OPT + ["-passes=verify", "B.bc", "-disable-output"], log)
        r["ir"] = digest(d / "B.bc")
        cmd(d, LLC + ["-verify-machineinstrs", "B.bc", "-o", "kernel.o"], log)
    r["obj"] = digest(d / "kernel.o")
    return r


def replay(k):
    r = dict(prep=prepare(k), runs={})
    p = expansion(k)
    r["pipeline"] = p
    for route, pol in [
        ("original", "ordinary"),
        ("B", "rustB"),
        ("standard", "default<O3>"),
        ("expanded", p),
    ]:
        if route == "B" and CASES[k]["lang"] != "rs":
            continue
        d = root(k) / route
        b = compile_to(k, d, pol)
        b["graph"] = link(k, d, 0, b["cmd"])
        r["runs"][route] = b
    return r


if __name__ == "__main__":
    os.sched_setaffinity(0, {0})
    for k in sys.argv[1:]:
        r = replay(k)
        for label, b in r["runs"].items():
            g = b["graph"]
            print(
                k,
                label,
                b["obj"][:7],
                g["hash"][:7],
                g["binary"][:7],
                g["entry"],
                g["size"],
            )
        r["samples"] = [sample(k, root(k) / "expanded", 401, 7) for _ in range(5)]
        print([list(map(int, q["ns"])) for q in r["samples"]])
        write(D / f"pilot-{k}.json.gz", r)
