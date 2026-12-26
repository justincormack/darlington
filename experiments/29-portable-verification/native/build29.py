"""Build E28 revisions and probe them with the independent E27 caller."""

import gzip
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import time

ROOT = Path(__file__).resolve().parent
W = ROOT.parents[2] / ".lake/e29-native"
OLD = ROOT.parents[1] / "28-compiler-decomposition/data"
E27 = ROOT.parents[1] / "27-representation-optimisation"
B = (
    Path(
        subprocess.check_output(
            ["rustc", "--print", "target-libdir"], text=True
        ).strip()
    ).parent
    / "bin"
)
TARGET = "x86-64-v3"
TRIPLE = "x86_64-unknown-linux-gnu"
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
    "--crate-type=lib",
    "kernel.rs",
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
    "-verify-machineinstrs",
]
CC = ["cc", "-O3", "-march=" + TARGET, "-DBITMAP", "-no-pie"]
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def read(f):
    with gzip.open(f, "rt") as data:
        return json.load(data)


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def run(d, log, argv, crash=False):
    def cpu():
        u = resource.getrusage(resource.RUSAGE_CHILDREN)
        return u.ru_utime + u.ru_stime

    t, c = time.time(), cpu()
    p = subprocess.run(argv, cwd=d, capture_output=True, text=True, timeout=30)
    log.append(
        dict(
            argv=argv, status=p.returncode, wall=time.time() - t, cpu=cpu() - c, start=t
        )
    )
    if p.returncode and not crash:
        raise ValueError(argv, p.stderr, p.returncode)
    return p.stdout


def build(d, key, policy, src=None):
    corpus = read(OLD / "corpus.json.gz")[key]
    d.mkdir(exist_ok=True, parents=True)
    (d / "kernel.rs").write_text(corpus["src"] if src is None else src)
    log = []
    r = dict(key=key, source=digest(d / "kernel.rs"), policy=policy, compile=log)
    if src is None:
        assert corpus["sha"] == r["source"]
    if policy == "ordinary":
        run(d, log, RUST + ["--emit=obj=kernel.o,llvm-bc=B.bc"])
    else:
        run(d, log, RUST + ["--emit=llvm-bc", "-Cno-prepopulate-passes", "-o", "A.bc"])
        r["A"] = digest(d / "A.bc")
        run(d, log, OPT + ["-passes=" + policy, "A.bc", "-o", "B.bc"])
        run(d, log, OPT + ["-passes=verify", "B.bc", "-disable-output"])
        run(d, log, LLC + ["B.bc", "-o", "kernel.o"])
    r.update(obj=digest(d / "kernel.o"), B=digest(d / "B.bc"))
    return r


def guarded(d, log, extra=()):
    asm = (
        (E27 / "abi.s")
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
    (d / "bound.c").write_text(
        (E27 / "driver.c")
        .read_text()
        .replace(
            "int main(int argc,char **argv){",
            """
void *saved, *top;
int main(int argc,char **argv) {
    char *base=mmap(NULL, 33*4096, PROT_NONE, MAP_PRIVATE|MAP_ANONYMOUS, -1,0);
    if (base==MAP_FAILED || sysconf(_SC_PAGESIZE)!=4096 ||
        mprotect(base+31*4096,4096,PROT_READ|PROT_WRITE)) exit(117);
    top=base+31*4096+atoi(getenv("BUDGET"))-(atoi(argv[2])%2)*16;""",
        )
    )
    run(
        d,
        log,
        CC + ["bound.s", "bound.c", "kernel.o", *extra, "-Wl,-z,now", "-o", "bound"],
    )
    return digest(d / "bound")


def guards(d, log, budget):
    for seed in ("602", "603"):
        run(
            d,
            log,
            ["env", "BUDGET=" + str(budget), "./bound", "check", seed],
            crash=True,
        )
    return [x["status"] for x in log[-2:]]


def pilot():
    out = {}
    for key in ["b2", "b3"]:
        for var in ["plain", "sroa", "rest", "cleanup"]:
            name = key + "-" + var
            old = read(OLD / "stack" / (name + ".json.gz"))
            d = W / "pilot" / name
            r = build(d, key, old["policy"])
            assert r["obj"] == old["obj"]
            r["guardlog"] = []
            r["guarded"] = guarded(d, r["guardlog"])
            r["status"] = guards(d, r["guardlog"], 4096)
            print(name, r["status"], flush=True)
            out[name] = r
    (ROOT / "pilot.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    pilot()
