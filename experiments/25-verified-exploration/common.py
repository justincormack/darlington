import os, sys, time, shutil, subprocess as sp, statistics as st, itertools as it, re, random, math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "23-property-discovery"))
from session import sha, write, read, table, records, TOOL, session

DATA = ROOT / "data"
WORK = ROOT.parents[1] / ".lake/e25"
CLOCK = []


def run(d, *args, stdin="", limit=120):
    t = time.monotonic()
    start = time.time()
    p = sp.run(
        args,
        cwd=d,
        input=stdin,
        text=True,
        capture_output=True,
        timeout=limit,
        env=dict(os.environ, LEAN_PATH=".", ELAN_TOOLCHAIN=TOOL),
    )
    CLOCK.append(
        dict(command=list(args), dir=d.name, start=start, wall=time.monotonic() - t, status=p.returncode)
    )
    if p.returncode:
        raise RuntimeError((args, p.returncode, p.stdout[-1800:], p.stderr[-900:]))
    return p.stdout


def prep(d):
    d.mkdir(exist_ok=True, parents=True)
    for name in ["Spec", "Start"]:
        shutil.copy(ROOT / (name + ".lean"), d)
        run(d, "lean", "-j1", "-o", name + ".olean", "-c", name + ".c", name + ".lean")
    shutil.copy(ROOT / "driver.c", d)


def export(i, name):
    return f"@[export scan{i}] def entry{i} (xs : Words) (fs : Flags) (h : xs.size = fs.size) : Words := {name} xs fs h\n"


def compile_src(d, src, names, pad=0):
    (d / "Solution.lean").write_text(src + "\n" + "".join(export(i, n) for i, n in enumerate(names)))
    (d / "entries.h").write_text(
        "".join(f"extern O *scan{i}(O*,O*,O*);\n" for i in range(len(names)))
        + "static worker workers[]={"
        + ",".join(f"scan{i}" for i in range(len(names)))
        + "};\n"
    )
    run(d, "lean", "-j1", "-o", "Solution.olean", "-c", "Solution.c", "Solution.lean")
    link(d, pad)
    return {
        f: sha((d / f).read_bytes())
        for f in ["Spec.lean", "Start.lean", "Solution.lean", "Solution.c", "entries.h", "bench"]
    }


def link(d, pad=0):
    (d / "pad.c").write_text(f'__asm__(".text\\n.fill {pad},1,0x90");')
    run(d, "cc", "-I" + run(d, "lean", "--print-prefix").strip() + "/include", "-O3", "-c", "driver.c")
    run(
        d,
        "leanc",
        "-O3",
        "Spec.c",
        "Start.c",
        "pad.c",
        *(["Engine.c"] if (d / "Engine.c").exists() else []),
        "Solution.c",
        "driver.o",
        "-o",
        "bench",
    )


def bench(d, lines, cpu=4):
    raw = run(
        d,
        "taskset",
        "-c",
        str(cpu),
        "./bench",
        stdin="".join(" ".join(map(str, r)) + "\n" for r in lines),
        limit=600,
    )
    rows = [list(map(int, l.split())) for l in raw.splitlines()]
    assert [r[0] for r in rows] == [r[0] for r in lines]
    return rows
