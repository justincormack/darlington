"""Rerun the public machine pilot in .lake/e33/machine."""
import gzip, hashlib, json, os, resource, subprocess, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = ROOT / ".lake/e33/machine"
W.mkdir(parents=True, exist_ok=True)
os.chdir(W)
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
LLVM = Path(subprocess.check_output(["rustc", "--print", "target-libdir"], text=True).strip()).parent / "bin"
LLC = LLVM / "llc"
assert "23.1.1-rust-1.99.1-stable" in subprocess.check_output([LLC, "--version"], text=True)
LOG = []

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(src, dest, *args):
    cmd = [str(LLC), "-O3", "-mcpu=x86-64-v3", "-relocation-model=pic", "-verify-machineinstrs", "-debug-pass=Arguments", *args]
    if dest.endswith(".o"):
        cmd.append("-filetype=obj")
    cmd.extend([str(src), "-o", dest])
    t = time.monotonic()
    cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.monotonic() - t
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    dcpu = u.ru_utime + u.ru_stime - cpu.ru_utime - cpu.ru_stime
    if p.returncode:
        raise ValueError(p.stderr)
    LOG.append(dict(cmd=cmd, src=sha(src), dest=sha(dest), wall=dt, cpu=dcpu, passes=p.stderr))
    Path("runs.json").write_text(json.dumps(LOG, indent=2))
    print(dest, sha(dest))

bc = HERE / "scan.bc"
run(bc, "uninterrupted.o")
for key, point in [("virtual", "before=greedy"), ("physical", "after=virtregrewriter")]:
    run(bc, key+".mir", "-stop-"+point)
    run(key+".mir", key+".o", "-start-"+point)

source = Path("physical.mir").read_text()
# Commutative byte addition modulo 256, both inputs have their last use here.
before = "VPADDBYrr killed renamable $ymm9, killed renamable $ymm13"
after = "VPADDBYrr killed renamable $ymm13, killed renamable $ymm9"
assert source.count(before) == 1
Path("swap.mir").write_text(source.replace(before, after))
run("swap.mir", "swap.o", "-start-after=virtregrewriter")

run(HERE / "transition.mir", "transition.o", "-start-before=greedy")
run(HERE / "transition.mir", "allocated.mir", "-start-before=greedy", "-stop-after=virtregrewriter")
run("allocated.mir", "allocated.o", "-start-after=virtregrewriter")

assert sha("physical.o") == sha("uninterrupted.o")
assert sha("allocated.o") == sha("transition.o")
assert sum(a != b for a,b in zip(Path("physical.o").read_bytes(), Path("swap.o").read_bytes(), strict=True)) == 2

run(HERE / "carry.mir", "carry.o", "-start-before=greedy")
run(HERE / "carry.mir", "carry-allocated.mir", "-start-before=greedy", "-stop-after=virtregrewriter")
run("carry-allocated.mir", "carry-allocated.o", "-start-after=virtregrewriter")
assert sha("carry.o") == sha("carry-allocated.o")

# Archive text representations and native objects separately from the public timings.
snapshots = {}
for row in LOG:
    dest = row["cmd"][-1]
    if dest.endswith(".o"):
        snapshots[dest] = dict(objectHex=Path(dest).read_bytes().hex(),
                               disassembly=subprocess.check_output(["objdump", "-dr", dest], text=True))
    else:
        snapshots[dest] = Path(dest).read_text()
receipt = dict(runs=LOG, snapshots=snapshots, llc=sha(LLC))
Path("artifacts.json.gz").write_bytes(gzip.compress(json.dumps(receipt).encode(), mtime=0))
expected = HERE / "artifacts.json.gz"
if expected.exists():
    archived = json.loads(gzip.decompress(expected.read_bytes()))
    assert archived["llc"] == receipt["llc"]
    for a,b in zip(archived["runs"], LOG, strict=True):
        assert (a["src"], a["dest"], a["passes"]) == (b["src"], b["dest"], b["passes"])
