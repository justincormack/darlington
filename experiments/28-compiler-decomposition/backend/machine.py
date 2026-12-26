"""Version-specific machine checkpoint tests. Retain original and edited compact MIR."""

from backend import *
from collections import Counter

CPTS = dict(
    selected="after=finalize-isel",
    beforeSchedule="before=machine-scheduler",
    virtual="before=greedy",
    physical="after=virtregrewriter",
    frame="after=prolog-epilog",
)


def metrics(body):
    records = []
    for fn in re.split(r"^---\s*$", body, flags=re.M):
        m = re.search("^name: +(.+)$", fn, re.M)
        if not m:
            continue
        name = m[1]
        code = fn.split("body:", 1)[1].split("...")[0]
        ins = [
            r.strip()
            for r in code.splitlines()
            if r.startswith("    ")
            and r.strip()
            and not r.strip().startswith(("successors:", "liveins:"))
        ]
        vreg = {}
        opnames = []
        for j, line in enumerate(ins):
            for v in set(re.findall(r"%(\d+)\b", line.split(" :: ")[0])):
                vreg.setdefault(v, []).append(j)
            opnames.append(
                next((v for v in line.split(" = ")[-1].split() if v[0].isupper()), "?")
            )
        spill = {
            int(idx)
            for idx in re.findall(r"\{ id: (\d+), name: '', type: spill-slot", fn)
        }
        reads = writes = 0
        for line in ins:
            if any(int(m) in spill for m in re.findall(r"%stack\.(\d+)", line)):
                reads += int("(load " in line)
                writes += int("(store " in line)
        records.append(
            dict(
                name=name,
                ops=dict(Counter(opnames)),
                opsHash=sha(" ".join(opnames).encode()),
                n=len(ins),
                frame=int(re.search(r"stackSize: +(\d+)", fn)[1]),
                copies=opnames.count("COPY"),
                classes=dict(Counter(re.findall(r"id: \d+, class: ([^,]+),", fn))),
                referenced=len(vreg),
                max_span=max([a[-1] - a[0] + 1 for a in vreg.values()] + [0]),
                spillSlots=len(spill),
                loads=reads,
                stores=writes,
            )
        )
    assert records and any(r["name"] == "work" for r in records)
    return records


def checkpoint(d, tag, point, pipeline="F", b="O3", archive=False):
    x = {}
    try:
        run(
            d, x, *llc(), *BACK[b], "-stop-" + point, pipeline + ".bc", "-o", tag + ".mir"
        )
        p = d / (tag + ".mir")
        data = p.read_text()
        x.update(digest=digest(p), stats=metrics(data))
        if archive:
            x["source"] = data
    except (sp.TimeoutExpired, ValueError) as e:
        x["error"] = str(e)
    return x


def patch(d, x, tag):
    text = (d / (tag + ".mir")).read_text()
    body = text.split("body:", 1)[1]
    # Dead EFLAGS makes INC and ADD 1 interchangeable, including carry.
    result, n = re.subn(
        r"INC64r ([^,\n]+), implicit-def dead \$eflags",
        r"ADD64ri8 \1, 1, implicit-def dead $eflags",
        body,
    )
    assert n == 6 and "INC64r" not in result
    if tag == "physical":
        # Rename a non-argument caller-saved register in the entire leaf, including live-ins.
        assert "$r11" not in result and "CALL" not in result
        assert "$r9" not in text.split("body:", 1)[0] and "$r9" in result
        result = result.replace("$r9", "$r11")
    p = d / (tag + "-edit.mir")
    p.write_text(text.split("body:", 1)[0] + "body:" + result)
    x["edit"] = p.read_text()
    return p.name


def resume(d, s, tag, point, mode, orig):
    x = {}
    try:
        src = tag + ".mir"
        if mode == "edit":
            src = patch(d, x, tag)
        if mode == "cp":
            run(d, x, *llc(), "-O3", "-run-pass=machine-cp", src, "-o", "cp.mir")
            src = "cp.mir"
            x["edit"] = (d / src).read_text()
        run(
            d,
            x,
            *llc(),
            "-O3",
            "-start-" + point,
            "-filetype=obj",
            "-debug-pass=Arguments",
            src,
            "-o",
            "kernel.o",
        )
        x["object"] = digest(d / "kernel.o")
        if x["object"] == orig["object"]:
            x["reuse"] = "F-O3"
            x["pads"] = orig["pads"]
        else:
            check(d, TASK[s], x, tag + "-" + mode)
    except (ValueError, sp.TimeoutExpired) as e:
        x["failure"] = str(e)
    return x


def study():
    records = {}
    for s in list(TASK)[:-1]:
        print(s, flush=True)
        d = W / s
        baseline = read(D / (s + ".json.gz"))
        for k, r in baseline.items():
            if k.endswith("-O3") and k[0] in PIPES:
                assert r["input"] == digest(d / (k[0] + ".bc"))
        row = records[s] = dict(checkpoints={}, variants={}, frames={})
        for tag, point in CPTS.items():
            y = checkpoint(
                d, tag, point, archive=s == "direct" or tag in ["virtual", "physical"]
            )
            row["checkpoints"][tag] = y
            if "error" in y:
                continue
            if tag in ["virtual", "physical"]:
                modes = ["clean"]
                if s == "direct":
                    modes.append("edit")
                    if tag == "physical":
                        modes.append("cp")
                for m in modes:
                    z = resume(d, s, tag, point, m, baseline["F-O3"])
                    row["variants"][tag + "-" + m] = z
                    print(tag, m, z.get("failure", z.get("reuse", "new")), flush=True)
        for n, b in product(PIPES, BACK):
            k = n + "-" + b
            row["frames"][k] = checkpoint(d, "frame", CPTS["frame"], n, b)
            if n == "F" and b in ["basic", "noSched", "fast"]:
                for name in ["selected", "physical"]:
                    row["checkpoints"][name + "-" + b] = checkpoint(
                        d, name + "-" + b, CPTS[name], n, b, True
                    )
    save(D / "machine.json.gz", records)


if __name__ == "__main__":
    native()
    study()
