"""Re-time final nominations and matched endpoints in interleaved single-core blocks."""

from evaluate import *


def finalists(t):
    ids = {
        r[k]
        for r in records(DATA / "matched.csv")
        if r["task"] == t and r["horizon"] == "80"
        for k in ["id", "start"]
    }
    ids.update(
        r["id"]
        for r in records(DATA / "nominations.csv")
        if r["task"] == t and r["horizon"] == "170"
    )
    return sorted(k for k in ids if "error" not in outcome(k))


def paired(job, cpu):
    t, pad = job
    sources = read(DATA / "frozen.json.gz")
    keys = finalists(t)
    rng = random.Random(2640 + pad)
    r = dict(cpu=cpu, task=t, pad=pad, builds={}, runs=[])
    dirs = {}
    for k in keys:
        d = directory(t, sources[k], 3)
        if pad:
            d = WORK / "placements" / str(pad) / k
            setup(d, t)
            (d / "candidate.rs").write_text(sources[k])
            b = outcome(k)["build"]
            _, cc = lab.execute(d, b["cc"]["args"], cpu)
            flags = ["-Clink-arg=-Wl,--build-id=0x" + "26" * pad]
            if pad in (16, 48):
                (d / "pad.s").write_text(
                    '.section .text.labpad,"ax",@progbits\n.globl labpad\nlabpad:\n.space '
                    + str(pad)
                    + ', 0x90\n.section .note.GNU-stack,"",@progbits\n'
                )
                (d / "order.txt").write_text("labpad\n")
                sp.run(["as", "pad.s", "-o", "pad.o"], check=True, cwd=d)
                flags = [
                    "-Clink-arg=pad.o",
                    "-Clink-arg=-Wl,--undefined=labpad,--symbol-ordering-file=order.txt",
                ]
            _, ld = lab.execute(d, [*b["ld"]["args"], *flags], cpu)
            _, check = lab.execute(d, ["./bench"], cpu)
            r["builds"][k] = dict(
                cc=cc,
                ld=ld,
                check=check,
                binary=sha((d / "bench").read_bytes()),
                graph=graph(d),
            )
        else:
            assert sha((d / "bench").read_bytes()) == outcome(k)["build"]["binary"]
        dirs[k] = d
    for i in RES:
        rng.shuffle(keys)
        for k in keys:
            r["runs"].append(
                dict(id=k, seed=i, **lab.run(dirs[k], cpu, i, 9, range(6), order=pad))
            )
    write(DATA / f"pair-{t}-{pad}.json.gz", r)


if __name__ == "__main__":
    if "shift" not in sys.argv:
        work([(t, n) for t in TASKS for n in [0, 4, 36]], paired)
    work([(t, n) for t in TASKS for n in [16, 48]], paired)
