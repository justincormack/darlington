"""Reserve rebuild, independent Lean replay and paired measurements."""

from nominate import *
from trial import compile_worker
from bench27 import link, sample, validate, times
from session import records
import re, statistics, resource, subprocess
from continuation import extension

SEEDS = (91283, 75229, 56117, 94781, 67121)
PADS = (0, 32)
MEASURE = WORK / "reserve"


def uid(t, z):
    return t + "-" + sha(json.dumps([z["src"], z["kind"], z["seq"]]))[:16]


def specifications():
    assert records(DATA / "nominations.csv") == [
        {k: str(v) for k, v in x.items()} for x in audit_packets()
    ]
    builds = {}
    proofs = {}
    names = {}

    def add(t, key, z, pub=False):
        i = uid(t, z)
        names[key] = i
        x = builds.setdefault(i, dict(t=t, kind=z["kind"], seq=z["seq"], src=z["src"]))
        if pub:
            for field in ["obj", "binary", "bc", "input"]:
                if field in z:
                    assert x.setdefault(field, z[field]) == z[field]

    def need(t, arm, z):
        if z["ok"]:
            rec = dict(
                t=t,
                arm=arm if arm == "C" else "AB",
                proof=z["proof"].removesuffix("\n"),
                witness=z["witness"],
            )
            assert proofs.setdefault(z["proofProgram"], rec) == rec

    for t in tasks:
        z = starter(t)
        add(t, t, z, True)
        need(t, "C", z)
    for r in sessions():
        t, a, b, c = r["job"]
        for i, z in enumerate(r["attempts"]):
            need(t, a, z)
            if z["kind"] == "rs" and z["seq"] != FULL:
                add(t, r["key"] + "/rustc/" + str(i), dict(z, seq=FULL))
        # Contrast the public full-Rust favourite and every accepted custom pass
        # recipe with the corresponding starter and ordinary build.
        own = [
            (z["score"], z["end"], i)
            for i, z in enumerate(r["attempts"])
            if z["ok"] and z["end"] <= long and z["seq"] == FULL and z["kind"] == "rs"
        ]
        if own:
            _, _, i = min(own)
            add(t, r["key"] + "/ordinary", code(r, i), True)
        for i, z in enumerate(r["attempts"]):
            if z["ok"] and z["kind"] == "rs" and z["seq"] != FULL:
                label = r["key"] + "/passes/" + str(i)
                add(t, label, z, True)
                add(t, label + "/starter", dict(starter(t), seq=z["seq"]))
                smaller = drop(z["seq"])
                if smaller:
                    add(t, label + "/shorter", dict(z, seq=smaller))
        for v in choices(r):
            if v["pick"] < 0:
                continue
            z = code(r, v["pick"])
            label = r["key"] + "/" + str(v["pick"])
            add(t, label, z, True)
            if z["kind"] == "rs" and z["seq"] != FULL:
                add(t, label + "/starter", dict(starter(t), seq=z["seq"]))
                smaller = drop(z["seq"])
                if smaller:
                    add(t, label + "/shorter", dict(z, seq=smaller))
    assert records(DATA / "extensions.csv") == [
        {k: str(v) for k, v in x.items()} for r, x, z in extension()
    ]
    for r, x, z in extension():
        add("compact", r["key"], z, True)
        need("compact", "C", z)
        own = [
            (z["score"], z["end"], i)
            for i, z in enumerate(r["attempts"])
            if z["ok"] and z["end"] <= r["limit"]
        ]
        if own:
            _, _, i = min(own)
            add("compact", r["key"] + "/own", r["attempts"][i], True)
    return dict(builds=builds, proofs=proofs, names=names)


def drop(seq):
    m = re.match(r"^(.+),(?:function\([a-z0-9-]+\)|[a-z0-9-]+)$", seq)
    return m[1] if m else None


def prove(item):
    key, z = item
    t = z["t"]
    st, c = time.monotonic(), cpu()

    def source(with_helpers):
        lemmas = helpers(t, (OLD / "Models27.lean").read_text()) if with_helpers else ""
        src = (ROOT / (t + ".lean")).read_text().replace("-- HELPERS", lemmas)
        body = "\n".join("  " + s for s in z["proof"].splitlines())
        return src.replace("-- PROOF", body) + (ROOT / (t + ".eval")).read_text()

    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        d = Path(tmp)
        extra = z["arm"] == "C"
        text = source(extra)
        assert sha(text) == key
        (d / "Audit.lean").write_text(text)
        raw = run(d, "lean", "Audit.lean")
        pre, listing = raw.split("'Models27.delivery' depends on axioms: [")
        ax, output = listing.split("]", 1)
        assert set(ax.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
        vals = json.loads(output)
        witness = "".join(
            (" ".join(map(str, v)) if type(v) == list else str(v)) + "\n" for v in vals
        )
        assert sha(witness) == z["witness"] == starter(t)["witness"]
        result = dict(**z, axes=ax, wall=time.monotonic() - st, cpu=cpu() - c)
        if extra:
            st, c = time.monotonic(), cpu()
            (d / "Direct.lean").write_text(source(False).split("#eval")[0])
            try:
                run(d, "lean", "Direct.lean")
                result["without"] = "pass"
            except ValueError as e:
                result["without"] = str(e)
            result.update(removeWall=time.monotonic() - st, removeCPU=cpu() - c)
        return key, result


def compile_case(item):
    i, z = item
    start, c = time.monotonic(), cpu()
    dst = MEASURE / i
    dst.mkdir(parents=True, exist_ok=True)
    t = z["t"]
    result = dict(ok=False, links={})
    try:
        with tempfile.TemporaryDirectory(dir=WORK) as tmp:
            d = Path(tmp)
            gate(d, t)
            (d / SOURCE[z["kind"]]).write_text(z["src"])
            now = time.monotonic()
            result["cmd"] = compile_worker(d, z["kind"], z["seq"], z["src"], "C")
            result["build"] = time.monotonic() - now
            result["obj"] = digest(d, "kernel.o")
            if "obj" in z:
                assert z["obj"] == result["obj"]
            if z["kind"] != "s" and z["seq"] != FULL:
                result.update(
                    bc=digest(d, "final.bc"),
                    input=digest(d, "input.bc" if z["kind"] == "rs" else "edit.ll"),
                )
                if "bc" in z:
                    assert z["bc"] == result["bc"] and z["input"] == result["input"]
            result.update(
                asm=(d / "disassembly.txt").read_text(),
                sections=run(d, "objdump", "-s", "kernel.o"),
                driver=digest(d, "driver.o"),
                abi=digest(d, "abi.o"),
            )
            for pad in PADS:
                now = time.monotonic()
                link(d, pad)
                dt = time.monotonic() - now
                h = digest(d, "program")
                if pad == 0 and "binary" in z:
                    assert h == z["binary"]
                entry = int(
                    next(
                        l.split()[0]
                        for l in run(d, "nm", "program").splitlines()
                        if l.endswith(" T work")
                    ),
                    16,
                )
                g = dict(
                    entry=entry,
                    binary=h,
                    link=dt,
                    asm=run(d, "objdump", "--disassemble=work", "-Mintel", "program"),
                    const=run(d, "objdump", "-s", "-j", ".rodata", "program"),
                )
                result["links"][str(pad)] = g
                now = time.monotonic()
                for seed in SEEDS:
                    validate(d, seed)
                witness = run(d, "./program", "witness", str(SEEDS[0]))
                g["witness"] = sha(witness)
                if g["witness"] != starter(t)["witness"]:
                    raise ValueError("mismatch")
                g["test"] = time.monotonic() - now
                directory = dst / str(pad)
                directory.mkdir(exist_ok=True)
                shutil.copy(d / "program", directory)
            assert len({x["entry"] % 64 for x in result["links"].values()}) == 2
            result["ok"] = True
    except (ValueError, subprocess.TimeoutExpired) as e:
        result["error"] = str(e)
    result.update(wall=time.monotonic() - start, cpu=cpu() - c)
    return i, result


def sibling():
    line = next(
        x for x in Path("/proc/stat").read_text().splitlines() if x.startswith("cpu13 ")
    )
    v = list(map(int, line.split()[1:9]))
    return sum(v) - sum(v[3:5])


def paired(spec, results):
    os.sched_setaffinity(0, {5})
    rng = random.Random(295070)
    rows = []
    jobs = [
        (i, str(p), s)
        for i in sorted(results)
        if results[i]["ok"]
        for p in PADS
        for s in SEEDS
    ]
    rng.shuffle(jobs)
    for i, p, s in jobs:
        ref = spec["names"][spec["builds"][i]["t"]]
        side = [("worker", i), ("ref", ref)]
        rng.shuffle(side)
        r = dict(worker=i, pad=p, seed=s, order=side[0][0])
        for which, k in side:
            d = MEASURE / k / p
            assert digest(d, "program") == results[k]["links"][p]["binary"]
            st, b = time.time(), sibling()
            vals = sample(d, s, 17)
            r[which + "Run"] = dict(
                start=st,
                busy=sibling() - b,
                elapsed=time.time() - st,
                ns=times(vals),
                raw=vals,
            )
        rows.append(r)
    return rows


def execute():
    os.sched_setaffinity(0, set(cpus))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    st, c = time.time(), cpu()
    spec = specifications()
    print(len(spec["builds"]), "builds", len(spec["proofs"]), "proofs", flush=True)
    with pool.ProcessPoolExecutor(3) as ex:
        proofs = dict(ex.map(prove, spec["proofs"].items()))
        results = dict(ex.map(compile_case, spec["builds"].items()))
    done = time.time()
    print(
        "checks",
        done - st,
        "failures",
        [(k, z.get("error", "")[:100]) for k, z in results.items() if not z["ok"]],
        flush=True,
    )
    rows = paired(spec, results)
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(
        DATA / "reserve.json.gz",
        dict(
            spec=spec,
            proofs=proofs,
            results=results,
            measurements=rows,
            start=st,
            done=done,
            end=time.time(),
            cpu=cpu() - c,
            peakKiB=usage.ru_maxrss,
        ),
    )
    print("total", time.time() - st)


if __name__ == "__main__":
    execute()
