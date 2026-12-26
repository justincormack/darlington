import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "27-representation-optimisation")
)
from trial import *
import random, tempfile, shutil, concurrent.futures as cf

ROOT = Path(__file__).resolve().parent
EXP = ROOT.parents[1]
OLD = EXP / "27-representation-optimisation"
WORK = EXP.parent / ".lake/e28-agents"
DATA = ROOT / "data"
WORK.mkdir(exist_ok=True, parents=True)
os.environ["W"] = str(WORK)
sys.path.insert(0, str(EXP / "23-property-discovery"))
from session import write, read, session, table, records

os.sched_setaffinity(0, {6, 7})
tasks = ["compact", "bitmap"]


def prep(d, t):
    d.mkdir(parents=True, exist_ok=True)
    for f in ("abi.s", "driver.c", "bench27.py"):
        shutil.copy(OLD / f, d / f)
    shutil.copy(OLD / t / "start.rs", d / "kernel.rs")
    shutil.copy(ROOT / "trial.py", d / "trial.py")
    run(
        d,
        "cc",
        "-O3",
        "-march=x86-64-v3",
        "-D" + t.upper(),
        "-c",
        "driver.c",
        "-o",
        "driver.o",
    )
    run(d, "cc", "-c", "abi.s", "-o", "abi.o")


def test(d, seq, ordinary=""):
    st = time.monotonic()
    cmd = compile_ir(d, "rs", seq, ordinary)
    link(d)
    bt = time.monotonic() - st
    validate(d, 23)
    rows = sample(d, 23, 9)
    result = dict(
        build=bt,
        rows=rows,
        ns=times(rows),
        cmd=cmd,
        asm=(d / "disassembly.txt").read_text(),
        obj=sha((d / "kernel.o").read_bytes()),
        binary=sha((d / "program").read_bytes()),
    )
    return result


if __name__ == "__main__":
    os.sched_setaffinity(0, {6})
    pilot = {}
    for t in tasks:
        d = WORK / t
        prep(d, t)
        for name, seq, ordinary in [
            ("native", full, "native"),
            ("emitted", full, "bc"),
            ("full", full, ""),
            ("base", base, ""),
            ("inline", "cgscc(inline),function(sroa,instcombine,simplifycfg)", ""),
            ("unroll", base + ",function(loop-unroll)", ""),
            ("vector", base + ",function(loop(loop-rotate),loop-vectorize)", ""),
        ]:
            try:
                r = test(d, seq, ordinary)
            except Exception as e:
                print(t, name, str(e)[:200])
                pilot[t + name] = dict(error=str(e))
                continue
            pilot[t + name] = r
            print(
                t,
                name,
                r["binary"][:8],
                list(map(round, r["ns"])),
                round(r["build"], 3),
            )
    write(DATA / "pilot.json.gz", pilot)
