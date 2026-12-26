"""Independent section 28.5 cohort. Build and check, then measure frozen workers."""

import sys, os, csv, gzip, hashlib, json, random, re, resource, shutil, subprocess as sp
import statistics as st, time
from pathlib import Path
from itertools import product

ROOT = Path(__file__).resolve().parent
P = ROOT.parents[1] / "27-representation-optimisation"
D = ROOT / "data"
W = ROOT.parents[2] / ".lake/e28-backend"
sys.path.insert(0, str(P))
from functools import cache
from bench27 import sample, times, link, validate, sha


def native():
    # Importing the old driver also sets affinity. Constrain it to this cohort.
    import context27

    os.sched_setaffinity(0, {4, 5})
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    for d in [D, W]:
        d.mkdir(exist_ok=True, parents=True)
    return context27


@cache
def compiler_bin():
    return Path(
        sp.check_output(["rustc", "--print", "target-libdir"], text=True).strip()
    ).parent / "bin"


def llc():
    return [
        compiler_bin() / "llc", "-mcpu=x86-64-v3",
        "-relocation-model=pic", "-verify-machineinstrs",
    ]


RUST = "rustc --edition=2021 --crate-type=lib -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 kernel.rs".split()
CLEAN = "function(sroa,instcombine,simplifycfg)"
M = "always-inline," + CLEAN
PIPES = {"M": M, "R": M + ",cgscc(inline)," + CLEAN + ",globaldce", "F": "default<O3>"}
BACK = {
    "O3": ["-O3"],
    "O0": ["-O0"],
    "fast": ["-O3", "-fast-isel", "-fast-isel-report-on-fallback"],
    "basic": ["-O3", "-regalloc=basic"],
    "noSched": ["-O3", "-enable-misched=false"],
    "noPeep": ["-O3", "-disable-peephole"],
    "noCopy": ["-O3", "-disable-copyprop"],
    "noPlace": ["-O3", "-disable-block-placement"],
}
TASK = {
    "direct": "compact",
    "scan": "bitmap",
    "avx": "bitmap",
    "packed": "compact",
    "asm": "compact",
}
SEEDS = (641, 647, 653, 659, 661)
PADS = (0, 32)


def read(p):
    return json.loads(gzip.decompress(p.read_bytes()))


def save(p, r):
    p.write_bytes(gzip.compress(json.dumps(r, sort_keys=True).encode(), mtime=0))


def digest(p):
    return sha(p.read_bytes())


def cpu():
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime + u.ru_stime


def run(d, r, *cmd):
    t = time.perf_counter()
    u = cpu()
    p = sp.run(cmd, text=True, capture_output=True, cwd=d, timeout=12)
    r.setdefault("tools", []).append(
        dict(
            cmd=list(map(str, cmd)),
            wall=time.perf_counter() - t,
            cpu=cpu() - u,
            rc=p.returncode,
            err=p.stderr,
        )
    )
    if p.returncode:
        raise ValueError(f"{cmd[0]} {p.returncode}: " + p.stderr[:240])
    return p.stdout


def source(s):
    if s == "avx":
        return (ROOT / "vector.rs").read_text()
    if s == "packed":
        return read(P / "data/compact-HD1.json.gz")["attempts"][0]["src"]
    return (P / TASK[s] / ("matched.s" if s == "asm" else "start.rs")).read_text()


def stack(d, t, r):
    # Identical work object. ABI caller switches to a private stack on entry.
    asm = (
        (P / "abi.s")
        .read_text()
        .replace(
            "    call work",
            """    mov [rip + saved], rsp
    mov rsp, [rip + top]
    call work
    cmp rsp, [rip + top]
    jne .Lbad
    mov rsp, [rip + saved]""",
        )
    )
    (d / "bound.s").write_text(asm)
    c = (
        (P / "driver.c")
        .read_text()
        .replace(
            "int main(int argc,char **argv){",
            """
void *saved, *top;
int main(int argc,char **argv) {
   char *pages=mmap(NULL, 3*4096, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS, -1,0);
   if (pages==MAP_FAILED || sysconf(_SC_PAGESIZE)!=4096 ||
       mprotect(pages+4096,4096,PROT_READ|PROT_WRITE)) exit(117);
   top=pages+8192-(atoi(argv[2])%2)*16;""",
        )
    )
    (d / "bound.c").write_text(c)
    run(
        d,
        r,
        "cc",
        "-O3",
        "-march=x86-64-v3",
        "-D" + t.upper(),
        "-no-pie",
        "bound.s",
        "bound.c",
        "kernel.o",
        "-o",
        "bound",
    )
    for seed in [602, 603]:
        run(d, r, "./bound", "check", str(seed))
    r["bounded"] = digest(d / "bound")


def check(d, t, r, key):
    from fingerprint27 import fingerprint
    from hidden27 import extra

    dst = d / key
    dst.mkdir(exist_ok=True)
    start = time.perf_counter()
    r["object"] = digest(d / "kernel.o")
    r["undefined"] = run(d, r, "nm", "-u", "kernel.o")
    if any(
        l.split()[-1] not in ["_GLOBAL_OFFSET_TABLE_", "memcpy", "memset", "memmove"]
        for l in r["undefined"].splitlines()
    ):
        raise ValueError("unexpected symbol: " + r["undefined"][:150])
    stack(d, t, r)
    r["extra"] = extra(d, t, False)
    r["pads"] = {}
    for n in PADS:
        link(d, n)
        g = fingerprint(d)
        validate(d, 601)
        shutil.copy(d / "program", dst / f"p{n}")
        r["pads"][str(n)] = g
    assert r["pads"]["0"]["entry"] != r["pads"]["32"]["entry"]
    r["checkTime"] = time.perf_counter() - start


def lower(d, r, f, opt):
    r["input"] = digest(d / f)
    run(
        d,
        r,
        *llc(),
        *BACK[opt],
        "-debug-pass=Arguments",
        "-filetype=obj",
        f,
        "-o",
        "kernel.o",
    )
    assert r["input"] == digest(d / f)


def prep0(d, s):
    from context27 import prep

    prep(d, TASK[s], "A" if s == "asm" else "H", 601, source(s))


def one(s):
    opt = [compiler_bin() / "opt", "-mcpu=x86-64-v3", "-verify-each"]
    t = TASK[s]
    d = W / s
    prep0(d, s)
    r = dict(src=source(s), driver=digest(d / "driver.o"), abi=digest(d / "abi.o"))
    if s == "asm":
        run(d, r, "cc", "-march=x86-64-v3", "-c", "kernel.s", "-o", "kernel.o")
        check(d, t, r, "ref")
        return {"ref": r}
    run(d, r, *RUST, "--emit=obj", "-o", "kernel.o")
    check(d, t, r, "ref")
    run(d, r, *RUST, "--emit=llvm-bc", "-o", "normal.bc")
    run(
        d,
        r,
        *RUST,
        "--emit=llvm-bc",
        "-Cno-prepopulate-passes",
        "-Cllvm-args=-print-after-all",
        "-o",
        "A.bc",
    )
    r["A"] = digest(d / "A.bc")
    rows = {"ref": r}
    for n in ["B", "F", "exp", "M", "R"]:
        v = rows[n + "-O3"] = {}
        f = n + ".bc"
        if n == "B":
            shutil.copy(d / "normal.bc", d / f)
        else:
            passes = PIPES.get(n, PIPES["F"])
            if n == "exp":
                passes = rows["F-O3"]["expanded"]
                v["expanded"] = passes
            else:
                v["expanded"] = run(
                    d,
                    v,
                    *opt,
                    "-passes=" + passes,
                    "-disable-output",
                    "-print-pipeline-passes",
                    "A.bc",
                ).strip()
            run(d, v, *opt, "-passes=" + passes, "-debug-pass-manager", "A.bc", "-o", f)
        v["llvm"] = run(d, v, compiler_bin() / "llvm-dis", f, "-o", "-")
        lower(d, v, f, "O3")
        check(d, t, v, n + "-O3")
    assert rows["F-O3"]["object"] == rows["exp-O3"]["object"]
    return rows


def variants(s, rows):
    d = W / s
    for n, opt in product(PIPES, list(BACK)[1:]):
        v = rows[n + "-" + opt] = {}
        try:
            lower(d, v, n + ".bc", opt)
            assert v["input"] == rows[n + "-O3"]["input"]
            check(d, TASK[s], v, n + "-" + opt)
        except (ValueError, sp.TimeoutExpired) as exc:
            v["failure"] = str(exc)
            print(s, n, opt, "failed", exc, flush=True)


def snapshot(s, rows):
    d = W / s
    for k, r in rows.items():
        if "failure" in r:
            continue
        dst = d / k
        for n in PADS:
            assert digest(dst / f"p{n}") == r["pads"][str(n)]["bin"]


def make(s):
    d = W / s
    prep0(d, s)
    rows = one(s)
    if s != "asm":
        variants(s, rows)
    snapshot(s, rows)
    save(D / (s + ".json.gz"), rows)


if __name__ == "__main__":
    native()
    if sys.argv[1] == "pilot":
        rows = one("direct")
        snapshot("direct", rows)
        print([(k, v["pads"]["0"]["graph"][:8]) for k, v in rows.items()])
        save(D / "pilot.json.gz", rows)
    if sys.argv[1] == "build":
        for s in TASK:
            print("building", s, flush=True)
            make(s)
