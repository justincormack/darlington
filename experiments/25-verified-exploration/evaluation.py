from costs import *

sys.path.insert(0, str(ROOT))
from pilot import calibration, CS, ADDED


def meter(d, ids):
    src = (
        (d / "driver.c")
        .read_text()
        .replace("uint64_t t0=now();", "extern void start(void),stop(void); start(); uint64_t t0=now();")
        .replace("ns+=now()-t0;", "ns+=now()-t0;stop();")
    )
    (d / "measure.c").write_text(src)
    files = []
    for mod in ["Spec", "Start", "Engine", "Solution"]:
        f = d / (mod + ".c")
        if not f.exists():
            continue
        dest = "meter" + mod + ".c"
        (d / dest).write_text(f.read_text().replace("lean_mk_empty_array_with_capacity(", "reserve25("))
        files.append(dest)
    run(
        d,
        "cc",
        "-I" + run(d, "lean", "--print-prefix").strip() + "/include",
        "-O3",
        "-c",
        "measure.c",
        str(ROOT / "slots.c"),
    )
    run(
        d,
        "leanc",
        "-O3",
        *files,
        "measure.o",
        "slots.o",
        "-Wl,--wrap=lean_copy_expand_array_nonlinear",
        "-Wl,--wrap=lean_array_push",
        "-o",
        "probe",
    )
    out = run(
        d,
        "./probe",
        stdin="".join(f"{i} 111 8193 1 {h} {s} 1\n" for i in ids for h, s in [(0, 0), (1, 0), (1, 1)]),
    )
    return [list(map(int, l.split())) for l in out.splitlines()]


def replay_src(d, src):
    prep(d)
    files = compile_src(d, src, ["starter", "target"])
    (d / "Check.lean").write_text(CHECK)
    log = run(d, "lean", "-j1", "Check.lean")
    assert log.endswith("ACCEPT\n")
    graph = inspect(d, 2)[1]
    return dict(files=files, graph=graph, log=log, edges=edges(d, [1]), slots=meter(d, [1]))


def external(key, src, b, cpu):
    d = WORK / key
    t = time.monotonic()
    rec = replay_src(d, src)
    rec["setup"] = time.monotonic() - t
    rec["rows"] = {}
    for seed in [110 + b, 210 + b, 310 + b]:
        rec["rows"][seed] = [timed(d, [0, 1], jobs(q, seed), seed, 5, cpu) for q in range(7)]
    write(DATA / (key + "-native.json.gz"), rec)
    print(key, rec["graph"]["size"], rec["slots"][-1], flush=True)


def agent_replay(b, cpu):
    r = read(DATA / f"A{b}.json.gz")
    seen = set()
    for j, a in enumerate(r["attempts"]):
        if a.get("proved") and a["src"] not in seen:
            seen.add(a["src"])
            external(f"A{b}-{j}", a["src"], b, cpu)


def sweep():
    d = WORK / "all"
    slots = meter(d, range(201))
    write(DATA / "resources.json.gz", slots)
    for i in IDS:
        assert (slots[3 * i + 2][0] <= 8193) == allowed(i, 4), (i, slots[3 * i + 2])
    for b in range(1, 4):
        external("cal" + str(b), calibration(), b, 1)
        for seed in [210 + b, 310 + b]:
            rows = [
                timed(d, range(201) if seed < 300 else IDS, jobs(q, seed), seed, 5, 1) for q in range(7)
            ]
            write(DATA / f"sweep{seed}.json.gz", rows)
            print(seed, sum(r["wall"] for r in rows), flush=True)


if __name__ == "__main__":
    sweep()
