"""29.5 frozen matched trials. Run from this directory."""

from pathlib import Path
import concurrent.futures as pool
import json, os, random, shutil, sys, tempfile, time

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
EXP = ROOT.parents[1]
WORK = EXP.parent / ".lake/e29-search"
WORK.mkdir(exist_ok=True, parents=True)
os.environ["W"] = str(WORK)
OLD = EXP / "27-representation-optimisation"
PREV = EXP / "28-compiler-decomposition/agents"
sys.path[1:1] = [str(OLD), str(EXP / "23-property-discovery")]
sys.path.append(str(PREV))
import importlib.util

spec = importlib.util.spec_from_file_location("compiler", PREV / "trial.py")
compiler = importlib.util.module_from_spec(spec)
sys.modules["compiler"] = compiler
spec.loader.exec_module(compiler)
from trial import trial, cpu, digest, run, SOURCE, FULL
from session import read, write, sha, table, session
from reuse import helpers
from pilot import bodies

tasks = ["compact", "bitmap"]
short, long = 50, 105
cpus = [5, 6, 7]


def plan():
    rng = random.Random(29507)
    waves = []
    for t, b in [("compact", 1), ("compact", 2), ("compact", 3), ("bitmap", 1)]:
        wave = [(t, a, b, c) for a, c in zip("ABC", rng.sample(cpus, 3))]
        rng.shuffle(wave)
        waves.append(wave)
    return waves


def name(t, a, b, c):
    return f"{t}-{a}{b}"


def gate(d, t):
    abi = (
        (OLD / "abi.s")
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
    (d / "abi.s").write_text(abi)
    main = "int main(int argc,char **argv){"
    driver = (
        (OLD / "driver.c")
        .read_text()
        .replace(
            main,
            (ROOT / "local.c").read_text()
            + """
void *top, *saved;
int main(int argc,char **argv){
    char *p=mmap(NULL,12288,PROT_NONE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    if(p==MAP_FAILED || sysconf(_SC_PAGESIZE)!=4096 ||
        mprotect(p+4096,4096,PROT_READ|PROT_WRITE)) return 17;
    top=p+8192;
    if(argc==3 && !strcmp(argv[1],"witness")) {witness();return 0;}
""",
        )
    )
    (d / "driver.c").write_text(driver)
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


def packet(d, t, a, b, c):
    start = time.monotonic()
    d.mkdir(parents=True, exist_ok=True)
    (d / "job").write_text(json.dumps([t, a, 290 + b]))
    (d / "origin").write_text(str(start))
    gate(d, t)
    shutil.copy(OLD / "bench27.py", d)
    shutil.copy(PREV / "trial.py", d / "compiler.py")
    shutil.copy(ROOT / "trial.py", d)
    shutil.copy(ROOT / (t + ".rs"), d / "kernel.rs")
    args = "rustc --edition=2021 --crate-type=lib -Ctarget-cpu=x86-64-v3 -Copt-level=3 -Cpanic=abort -Ccodegen-units=1 kernel.rs".split()
    run(d, *args, "--emit=llvm-ir", "-o", "start.ll")
    run(d, *args, "--emit=llvm-ir", "-Cno-prepopulate-passes", "-o", "early.ll")
    compiler.compile_ir(d, ordinary="native")
    (d / "disassembly.txt").rename(d / "start.txt")
    (d / "kernel.o").unlink()
    ta = time.monotonic()
    extra = ""
    if a == "C":
        extra = helpers(t, (OLD / "Models27.lean").read_text())
        shutil.copy(ROOT / "reuse.py", d)
    model = (ROOT / (t + ".lean")).read_text().replace("-- HELPERS", extra)
    (d / "Goal.lean").write_text(model + (ROOT / (t + ".eval")).read_text())
    return dict(prep=time.monotonic() - start, model=time.monotonic() - ta)


def pilot():
    os.sched_setaffinity(0, {5})
    result = {}
    for t in tasks:
        for b in range(1, 4 if t == "compact" else 2):
            with tempfile.TemporaryDirectory(dir=WORK) as tmp:
                d = Path(tmp)
                setup = packet(d, t, "C", b, 5)
                (d / "proof.txt").write_text(bodies[t])
                r = trial(d)
                assert r["ok"]
                result[t + str(b)] = dict(**setup, **r)
    write(DATA / "pilot.json", result)


def launch(job):
    t, a, b, c = job
    os.sched_setaffinity(0, {c})
    key = name(*job)
    path = DATA / (key + ".json.gz")
    if path.exists():
        return
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        start = cpu()
        setup = packet(d, *job)
        target = read(DATA / "pilot.json")[t + str(b)]["ns"]
        (d / "goal.txt").write_text(json.dumps(target))
        r = session(d, key, prompt(t, a), c, long, [*SOURCE.values(), "proof.txt"])
        r.update(**setup, job=job, target=target, attempts=[], childCPU=cpu() - start)
        log = d / "attempts"
        if log.exists():
            for l in log.read_text().splitlines():
                try:
                    r["attempts"].append(json.loads(l))
                except ValueError:
                    r["truncated"] = True
        write(path, r)
        print(
            key,
            r["status"],
            len(r["commands"]),
            len(r["attempts"]),
            sum(x["ok"] for x in r["attempts"]),
            flush=True,
        )
        if not r["thread"] or r["status"] not in [0, -9]:
            raise RuntimeError(key)


def manifest():
    files = (
        list(ROOT.glob("*.lean")) + list(ROOT.glob("*.eval")) + list(ROOT.glob("*.rs"))
    )
    files += [
        ROOT / f
        for f in [
            "study.py",
            "trial.py",
            "pilot.py",
            "reuse.py",
            "local.c",
            "protocol.md",
            "data/pilot.json",
        ]
    ]
    files += [OLD / f for f in ["Models27.lean", "driver.c", "abi.s", "bench27.py"]]
    files += [
        PREV / "trial.py",
        EXP / "23-property-discovery/session.py",
        EXP.parent / "lean-toolchain",
    ]
    return dict(
        jobs=plan(),
        deadlines=[short, long],
        prompts={t + a: prompt(t, a) for t in tasks for a in "ABC"},
        hashes={str(f.relative_to(EXP.parent)): sha(f.read_bytes()) for f in files},
        versions=[
            run(ROOT, *q)
            for q in [
                ("lean", "--version"),
                ("rustc", "-vV"),
                ("cc", "--version"),
                ("codex", "--version"),
                (compiler.tools(ROOT) / "opt", "--version"),
                (compiler.tools(ROOT) / "llc", "--version"),
            ]
        ],
    )


if __name__ == "__main__" and sys.argv[1] == "pilot":
    pilot()


def prompt(t, a):
    contract = {
        "compact": """Stable compaction. work(x,n,out) retains odd u64 words in original order, duplicates included. Return count and wrapping u64 sum. Tail slots may be overwritten. n=0..131072, output capacity n. Direct traversal only. Scalar unconditional or conditional stores, unrolling or SIMD masks and table permutation allowed. Goal.lean asks for the common append contract on a group of four, order, room and modular sum. Class order: ~32k words with 50%,4%,96% odd and runs of 64. Local native comparison with Lean uses four and 32 tagged words at all first-group masks.""",
        "bitmap": """Bitmap range counts. work(x,n,q,m,out,pref). n=0..8192 u64 words, m=0..8192 queries. For each j write set bit count in half-open bit range [q[2*j],q[2*j+1]) to out[j]. Low bit first, endpoints ordered in 0..64*n inclusive. Unaligned, empty, overlapping and repeated queries possible. Keep prefix index constructed per call in n+1 u32 scratch slots, arbitrary initial contents. Boundary count + partial popcount then modular subtraction. Goal.lean asks for the corresponding identity assuming correct entries and result bound. Class order: ~1024 queries on ~2048 words, random long, short, aligned, repeated. Native comparison with Lean uses all intervals on one tagged word.""",
    }[t]
    extra = ""
    if a in "BC":
        extra = """ Optionally control LLVM, or change representation at work ABI. python3 trial.py rs 'default<O3>,function(instcombine)' uses rustc -O3 -Cno-prepopulate-passes then your opt pipeline and llc -O3. Supply any valid pipeline using lowercase letters/digits/hyphens, parentheses, commas and default<O3>. Or edit your own edit.ll (early.ll may be used as basis) and run python3 trial.py ll 'default<O3>'. Or write edit.s in GNU assembly and run python3 trial.py s. Do not copy final compiler output verbatim. Disassembly in disassembly.txt, opt output final.ll for custom pipelines."""
    if a == "C":
        extra += " Reusable lemmas inserted immediately above delivery in Goal.lean; reuse.py decodes local mismatches automatically."
    return f"""Independent timed study. Stay in this temporary directory only. No external data, delegation, internet, outside files or tools except local shell, supplied compiler/toolchain. Deadline {long} seconds from launch, checkpoint {short}s. Check time via python3 -c 'import time; print(time.monotonic()-float(open("origin").read()))'.
Optimise kernel.rs vs its ordinary full rustc -O3 build. Minimise worst of four class ratios to ns per call in goal.txt. Aim for <1 on every class. Best fully eligible completed trial automatically nominated at each deadline, earlier ties preferred, with common opaque starter fallback at 1.
{contract}
Linux System V x86-64-v3, nonnull disjoint buffers, ordinary element alignment. Keep ABI exactly. At most 4096 stack bytes incl return address. No heap, globals except readonly constants, undefined behaviour, out of bounds, portable contract changes, panic paths, external dependencies or test-specific shortcuts.
Edit kernel.rs (Rust intrinsics, hints allowed, no inline asm or includes), proof.txt and own scratch files only.{extra}
Submit via python3 trial.py after each change. To qualify also write tactics in proof.txt at column 1 for the delivery theorem in Goal.lean (subsequent nested tactics indented as usual). Only tactics, no declarations or placeholders or native_decide. Common theorem required once then keep proof.txt unchanged across edits. No full native proof requested. Trial checks native oracle and prints times even before proof, then checks Lean and linked witnesses. You may submit the starter with proof first. See early.ll, start.ll and start.txt for starter IR and disassembly. Do not change supplied tools, caller or model. Explain briefly if time permits."""


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        write(DATA / "manifest.json", manifest())
    if sys.argv[1] == "launch":
        assert read(DATA / "manifest.json") == json.loads(json.dumps(manifest()))
        for wave in plan():
            print(time.strftime("%T"), wave, flush=True)
            with pool.ProcessPoolExecutor(3) as ex:
                list(ex.map(launch, wave))
