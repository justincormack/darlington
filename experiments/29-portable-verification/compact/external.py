"""Post-selection transfer on independently written Experiment 27 discoveries."""

from bridge import generate
from blocks import *

sys.path.insert(0, str(P))
import bench27 as b


def entries():
    for kind in "HMA":
        for i in (1, 2, 3):
            name = kind + "D" + str(i)
            rows = read(P / "data" / f"compact-{name}.json.gz")["attempts"]
            attempt, worker = next((j, r) for j, r in enumerate(rows) if r.get("ok"))
            yield name, attempt, worker["src"], b.EXT[kind]


def constants(obj):
    for pc, end, op, a in decode(obj):
        if op != "lea":
            continue
        m = re.fullmatch(r"\[rip\+(0x[0-9a-f]+)\]", a[1])
        if not m:
            continue
        base = end + int(m[1], 0)
        for width in (1, 4):
            if (
                base < obj["base"]
                or base + 128 * width > obj["base"] + len(obj["data"]) // 2
            ):
                continue
            raw = const(obj, base, 128 * width)

            def prefix(mask):
                want = [2 * i + j for i in selected(mask) for j in range(2)]
                return want == [
                    raw[(8 * mask + i) * width] & 7 for i in range(len(want))
                ]

            if all(prefix(mask) for mask in range(16)):
                yield dict(base=base, pc=pc, stores=[dict(width=width)])


def collect():
    import shutil

    data = {}
    for name, index, src, ext in entries():
        d = W / name
        d.mkdir(exist_ok=True, parents=True)
        for f in ["driver.c", "abi.s"]:
            shutil.copy(P / f, d)
        start = time.monotonic()
        (d / ("kernel." + ext)).write_text(src)
        b.run(
            d,
            "cc",
            "-O3",
            "-march=x86-64-v3",
            "-DCOMPACT",
            "-c",
            "driver.c",
            "-o",
            "driver.o",
        )
        b.run(d, "cc", "-c", "abi.s", "-o", "abi.o")
        build = b.build(d, name[0])
        b.validate(d, 1899)
        obj = extract((d / "program").read_bytes())
        assert build["bin"] == obj["binary"]
        mid = time.monotonic()
        cs = list(constants(obj))
        try:
            check(obj, "packed")
            reason = "covered"
        except (AssertionError, KeyError, ValueError, StopIteration, IndexError) as e:
            reason = repr(e)
        data[name] = dict(
            index=index,
            src=sha(src),
            obj=obj,
            build=build,
            tables=cs,
            block=reason,
            build_s=mid - start,
            check_s=time.monotonic() - mid,
        )
        print(name, reason, [c["stores"][0]["width"] for c in cs], flush=True)
    checks = {
        name + str(i): dict(obj=r["obj"], cert=c)
        for name, r in data.items()
        for i, c in enumerate(r["tables"])
    }
    text = generate(checks)
    f = W / "External.lean"
    f.write_text(text)
    start = time.monotonic()
    axioms = sp.check_output(["lean", f], text=True)
    assert (
        axioms.count("depends on axioms") == 1 + len(checks) and "sorryAx" not in axioms
    )
    write(
        D / "external.json.gz",
        dict(
            rows=data, lean=sha(text), stdout=axioms, seconds=time.monotonic() - start
        ),
    )


if __name__ == "__main__":
    collect()
