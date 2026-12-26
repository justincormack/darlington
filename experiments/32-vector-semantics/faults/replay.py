"""Generate the fixed controls, observe independently, then compare or record."""
import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path
from cases import CASES

start = time.monotonic()
here = Path(__file__).resolve().parent
root = here.parents[2]
work = root / ".lake/e32/faults"
e31 = root / "experiments/31-producer-evidence"
r1 = root / ".lake/e31/R1/0.so"
work.mkdir(parents=True, exist_ok=True)
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(*args, check=True, timeout=10):
    return subprocess.run(args, text=True, capture_output=True, check=check, timeout=timeout)

def compile_driver():
    # Keep E31 native's arithmetic, ABI and guards. Start each size at the upper
    # guard so an overrun faults before a wrong answer and print the arguments.
    for name, expected in (
        ("trace.c","81f3b65f2d8d75969265b6d5d59b8104456fad61daad6d64e546e2fe0af755d8"),
        ("native.c","ecc1b0fee5a22590d0dae748d12617dee0e69344a267cb94ffb9efc0abfed8c9"),
        ("probe.S","d70c5eada5414e2fba46db0a3455a975a65d07f40aa7c11e9c338e9924626f71")):
        assert digest(e31/name) == expected
    source = (e31 / "native.c").read_text()
    for before, after in [
        ("310001", "320031"),
        ("end=0; end<=1; ++end", "end=1; end>=0; --end"),
        ("int abi = probe", 'if (end && !p) fprintf(stderr, "guard n=%zu\\n", n); int abi = probe'),
        ('exit(1);', 'fprintf(stderr, "got=%llu want=%llu\\n", (unsigned long long)got, (unsigned long long)want); exit(1);')
    ]:
        assert source.count(before) == 1
        source = source.replace(before, after)
    (work / "native.c").write_text(source)
    run("gcc", "-O1", "-g", "-no-pie", here/"inject.c", here/"inject.S", "-ldl", "-o", work/"inject")
    run("gcc", "-O2", work/"native.c", e31/"probe.S", "-ldl", "-o", work/"native")
    run("gcc", "-O1", "-g", "-no-pie", e31/"trace.c", "-ldl", "-o", work/"trace")

def mutate():
    assert digest(r1) == "9c15f26e255eedd938c535a57eb5608389f1c34b636a7791a5066ed694262705"
    manifest = []
    for key, local, function, argument, patches in CASES:
        out = work / (key + ".so")
        b = bytearray(r1.read_bytes())
        edits = []
        for offset, replacement in patches:
            at, new = 0x1000 + offset, bytes.fromhex(replacement)
            old = b[at:at+len(new)]
            assert old != new and len(old) == len(new)
            b[at:at+len(new)] = new
            edits.append([hex(offset), old.hex(), new.hex()])
        out.write_bytes(b)
        manifest.append(dict(key=key, local=["invalid","valid"][local],
                             function=["invalid","valid"][function], sha256=digest(out),
                             argument=argument, edits=edits))
    return manifest

def native(path):
    p = run(work/"native", "test", "pair", path, check=False, timeout=30)
    return dict(rc=p.returncode, out=p.stdout.strip(), err=p.stderr.splitlines()[-3:])

def check_trace(stops):
    for n in (2,17,34,75):
        group = [s for s in stops if s["n"] == n]
        xs = group[-1]["words"]
        assert len(xs) == n
        m, end, i = n-1, (n-1)&~15, 0
        lanes = [0]*16
        delta = [(a^b).bit_count() for a,b in zip(xs,xs[1:])]
        pcs = [p for _ in range(end//16) for p in [0x60,0x156]]
        if end: pcs.append(0x15c)
        if end != m: pcs.append(0x197)
        assert [s["pc"] for s in group] == list(map(hex, pcs+[0x1c1]))
        for s in group:
            r, y, base = s["regs"], s["ymm"], s["base"]
            pc = int(s["pc"],16)
            if pc == 0x1c1:
                assert r["rax"] == sum(delta)
                continue
            if pc == 0x197:
                assert r["rdi"] == base+8*end and r["r9"] == xs[end]
                assert r["rcx"] == m-end and r["rax"] == sum(delta[:end])
                continue
            if pc == 0x156:
                lanes = [a+b for a,b in zip(lanes,delta[i:i+16])]
                i += 16
                assert bool(r["eflags"] & 64) == (i == end)
            assert r["rdi"] == base and r["rsi"] == base+end*8
            assert (r["rcx"],r["rdx"],r["rax"],r["r8"]) == (m,m-end,i,end)
            assert y[0][3] == xs[i] and y[1] == [0]*4
            assert y[2] == [0x0f0f0f0f0f0f0f0f]*4
            assert y[3] == [int.from_bytes(bytes(j.bit_count() for j in range(k,k+8)), "little")
                            for k in (0,8,0,8)]
            assert sum(y[4:],[]) == lanes and sum(lanes) == sum(delta[:i])

def observe():
    p = run("gdb","-q","-nx","-batch","-ex",f"source {here/'trace.py'}",
            "--args",work/"trace",r1,"pair","320001")
    line, = [line for line in p.stdout.splitlines() if line.startswith("STOPS ")]
    stops = json.loads(line[6:])
    check_trace(stops)
    return stops

def inject(path):
    p = run("gdb","-q","-nx","-batch","-ex",f"source {here/'inject.py'}",
            "--args",work/"inject",path)
    line, = [line for line in p.stdout.splitlines() if line.startswith("SAMPLE ")]
    sample = json.loads(line[7:])
    h, xs = sample["header"], sample["words"]
    y = h["ymm"]
    assert len(xs)==17 and h == dict(pc=96, i=0, m=16, tail=0, end=16, x=0, boundary=128, ymm=y)
    assert y[0][3] == xs[0] and y[1] == [0]*4 and y[2] == [0x0f0f0f0f0f0f0f0f]*4
    assert y[3] == [int.from_bytes(bytes(j.bit_count() for j in range(k,k+8)), "little")
                    for k in (0,8,0,8)]
    assert sum(sum(y[4:], [])) % 2**64 == 0
    if "fault" in sample:
        assert sample["fault"] == [0x78,136]
        return sample,"guard"
    nxt = sample["next"]
    assert nxt == dict(h,pc=nxt["pc"],i=16,ymm=nxt["ymm"])
    assert nxt["ymm"][0][3] == xs[-1] and nxt["ymm"][1:4] == y[1:4]
    want = sum((a^b).bit_count() for a,b in zip(xs,xs[1:]))
    got = sum(sum(nxt["ymm"][4:], [])) % 2**64
    sample.update(want=want,got=got)
    if nxt["pc"] != 0x15c:
        assert nxt["pc"] == 0x60
        return sample,"branch"
    return sample, "sum" if got != want else "ok"

def main():
    if sys.argv[1:] == ["build"]:
        assert mutate() == json.loads((here/"manifest.json").read_text())
        return
    record = sys.argv[1:] == ["record"]
    assert record or len(sys.argv)==1
    compile_driver()
    manifest = mutate()
    built = time.monotonic()
    stops = observe()
    traced = time.monotonic()
    logs = dict(R1=native(r1))
    baseline, result = inject(r1)
    assert result == "ok"
    groups = dict(R1=baseline)
    assert logs["R1"]["rc"] == 0
    for case in manifest:
        key = case["key"]
        result = logs[key] = native(work/(key+".so"))
        sample, status = inject(work/(key+".so"))
        assert sample["words"] == baseline["words"] and sample["header"] == baseline["header"]
        groups[key] = {k:v for k,v in sample.items() if k not in ("words","header")}
        groups[key]["status"] = status
        print(key, status, result, flush=True)
        assert (status == "ok") == (case["local"] == "valid")
        assert result["rc"] == (-11 if key in ("F05","F10","F20") else int(case["function"] == "invalid"))
        if not result["rc"]:
            assert result == logs["R1"]
    for name, obj in [("groups", groups), ("manifest", manifest), ("native", logs), ("trace", stops)]:
        path = here/(name+".json")
        if record:
            path.write_text(json.dumps(obj, indent=1)+"\n")
        elif name=="trace":
            check_trace(json.loads(path.read_text()))
        else:
            assert json.loads(path.read_text()) == obj
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    timing = dict(build_wall=built-start, trace_wall=traced-built,
                  validation_and_io_wall=time.monotonic()-traced, wall=time.monotonic()-start, cpu=time.process_time(),
                  child_cpu=children.ru_utime+children.ru_stime, peak_child_kib=children.ru_maxrss)
    print(timing)
    if record:
        (here/"timing.json").write_text(json.dumps(timing,indent=1)+"\n")

if __name__ == "__main__":
    main()
