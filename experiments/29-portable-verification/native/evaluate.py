"""Run actual linked checks. Keep timings of selective and full checks separate."""

from prepare import *
from stack import certificate, assess, trace, disassemble

LIMITS = (4096, 256)
RESULT = ROOT / "native.json.gz"


def measured(fn, *args):
    t, c = time.monotonic(), time.process_time()
    val = fn(*args)
    return dict(result=val, cpu=time.process_time() - c, wall=time.monotonic() - t)


def control():
    examples = {
        "red": ("488b442480c3", 136),
        "nop": ("90488b442480c3", 136),
        "below-red": ("488b842478ffffffc3", "unknown"),
        "sub-reg": ("4829c4c3", "unknown"),
        "indirect": ("ffe0", "unknown"),
        "implicit-update": ("c9c3", "unknown"),
        "sub-esp": ("83ec08c3", "unknown"),
        "join": ("740150c3", "unknown"),
        "aligned-call": ("53e8020000005bc35058c3", 32),
        "bad-call": ("e801000000c3c3", "unknown"),
        "save-boundary": ("488b0424c3", "unknown"),
        "unseen-index": ("89449c08c3", "unknown"),
    }
    tests = {}
    for name, (raw, want) in examples.items():
        r = trace(0, disassemble(bytes.fromhex(raw), 0), {}, 0)
        assert r.get("peak", r["status"]) == want, (name, r)
        tests[name] = [raw, r]
    a = W / "b2-cleanup/program0"
    b = W / "b2-plain/program0"
    tests["stale"] = assess(b, certificate(a), 4096)
    assert tests["stale"] == "stale"
    tests["libc"] = certificate(W / "p9-ordinary/libc")
    assert all(x["status"] == "unknown" for x in tests["libc"]["residues"])
    return tests


def validate(d, r):
    assert digest(d / "kernel.o") == r["obj"]
    assert digest(d / "bound") == r["bounded"]
    probes = []
    for q in r["programs"]:
        path = d / q["file"]
        assert digest(path) == q["binary"]
        calls = []
        run(d, calls, ["./" + q["file"], "check", "401"], crash=True)
        cert = measured(certificate, path)
        check = {str(n): measured(assess, path, cert["result"], n) for n in LIMITS}
        probes.append(dict(oracle=calls[0], static=cert, check=check))
    log = []
    status = {str(n): guards(d, log, n) for n in LIMITS}
    return dict(probes=probes, guard=log, status=status)


if __name__ == "__main__":
    checks = {}
    controls = control()
    for name, r in read(DATA)["builds"].items():
        v = validate(W / name, r)
        checks[name] = v
        print(
            name,
            [p["oracle"]["status"] for p in v["probes"]],
            [x["result"] for x in v["probes"][0]["check"].values()],
            v["status"],
            flush=True,
        )
    archive(RESULT, dict(controls=controls, checks=checks))
