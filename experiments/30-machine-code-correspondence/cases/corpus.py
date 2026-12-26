"""Reproduce immutable compaction links and check every caller before tracing."""

import resource
import shutil
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parents[1]
W = EXP.parent / ".lake/e30"
L = W / "links"
E29 = EXP / "29-portable-verification"
sys.path[:0] = [str(E29 / k) for k in ("search", "compact")]
import reserve as search
import fixed
import external
import bench27
from session import read, write, sha, records

if not __debug__:
    raise RuntimeError("requires Python assertions")

PADS = ("0", "32")
PREV = E29 / "search/data"
FIX = E29 / "compact/data"


def digest(path):
    return sha(path.read_bytes())


def relatives(x):
    return str(x).replace(str(EXP.parent) + "/", "$PROJECT/")


def sources():
    """Yield one recipe per distinct pair of binaries. Keep all provenance."""
    old = read(FIX / "manifest.json")
    for key in ("packed", "dword"):
        cases = {p: old["cases"][key + "-" + p] for p in PADS}
        yield key, dict(
            lineage="28-C2",
            source="E28 compact-C2/80" + (" + dword" if key == "dword" else ""),
            kind="rs",
            src=old["sources"][key],
            width=1 if key == "packed" else 4,
            seq="rustc",
            obj=cases["0"]["obj"],
            prior={p: v["binary"] for p, v in cases.items()},
        )

    earlier = read(FIX / "external.json.gz")["rows"]
    for key, attempt, src, kind in external.entries():
        a = earlier[key]
        assert a["index"] == attempt and sha(src) == a["src"]
        yield key, dict(
            lineage="27-" + key,
            source=f"E27 compact-{key}/{attempt}",
            kind=kind,
            src=src,
            width=a["tables"][0]["stores"][0]["width"],
            seq="O3" if kind != "s" else "asm",
            obj=a["build"]["obj"],
            prior={"0": a["build"]["bin"]},
        )

    old = read(PREV / "reserve.json.gz")
    transfer = read(PREV / "transfer.json.gz")["rows"]
    curves = records(PREV / "curves.csv")
    groups = {}
    for k, x in sorted(old["results"].items()):
        hashes = tuple(x["links"][p]["binary"] for p in PADS)
        if "width" in transfer[hashes[0]]:
            groups.setdefault(hashes, []).append(k)
    assert len(groups) == 23
    for hashes, recipes in groups.items():
        k = recipes[0]
        key = k[8:14]
        z = old["spec"]["builds"][k]
        x = old["results"][k]
        assert x["ok"]
        labels = sorted(a for a, b in old["spec"]["names"].items() if b in recipes)
        lineage = {
            "29-C1" if label.startswith("extend-") else "29-" + label.split("/")[0][8:]
            for label in labels
        }
        assert len(lineage) == 1
        nominations = [
            dict(
                session=c["key"],
                seconds=int(c["limit"]),
                worst=float(c["worst"]),
                build=c["build"],
                attempt=int(c["pick"]),
            )
            for c in curves
            if c["tier"] == "ok" and c["cold"] == "0" and c["build"] in recipes
        ]
        yield key, dict(
            lineage=lineage.pop(),
            source=labels,
            recipes=recipes,
            selected=k,
            kind=z["kind"],
            src=z["src"],
            seq=z["seq"],
            obj=x["obj"],
            width=transfer[hashes[0]]["width"],
            prior=dict(zip(PADS, hashes)),
            nominations=nominations,
        )


def capture(key, spec, tmp, archive):
    """Rebuild in scratch. Replay the independent guarded caller per object."""
    kind = spec["kind"]
    src = spec["src"]
    lineage = spec["lineage"]
    start = time.monotonic()
    search.gate(tmp, "compact")
    probe = [digest(tmp / f) for f in ("driver.o", "abi.o")]
    t1 = time.monotonic()
    if lineage.startswith("29-"):
        (tmp / search.SOURCE[kind]).write_text(src)
        cmd = search.compile_worker(tmp, kind, spec["seq"], src, "C")
    else:
        (tmp / ("kernel." + kind)).write_text(src)
        if lineage.startswith("27-"):
            cmd = [bench27.command(kind)]
        else:
            cmd = [archive[key + "-0"]["cmd"][0]["argv"]]
        bench27.run(tmp, *cmd[0])

    assert digest(tmp / "kernel.o") == spec["obj"]
    t2 = time.monotonic()
    bench27.link(tmp)
    bench27.validate(tmp, 3000)
    w = sha(bench27.run(tmp, "./program", "witness", "3000"))
    assert w == search.starter("compact")["witness"]
    guard = digest(tmp / "program")
    t3 = time.monotonic()
    if lineage.startswith("27-"):
        for f in ("driver.c", "abi.s"):
            shutil.copy(fixed.P / f, tmp)
        bench27.run(
            tmp,
            "cc",
            "-O3",
            "-march=x86-64-v3",
            "-DCOMPACT",
            "-c",
            "driver.c",
            "-o",
            "driver.o",
        )
        bench27.run(tmp, "cc", "-c", "abi.s", "-o", "abi.o")
    t4 = time.monotonic()
    entries = {}
    binding = dict(
        compile=[[relatives(v) for v in c] for c in cmd],
        probe=probe,
        guard=guard,
        witness=w,
        **{k: v for k, v in spec.items() if k != "src"},
        sha=sha(src),
    )
    if (tmp / "final.bc").exists():
        binding["ir"] = {k: digest(tmp / k) for k in ("input.bc", "final.bc")}
    if not lineage.startswith("28-"):
        binding["caller"] = [digest(tmp / f) for f in ("driver.o", "abi.o")]
    links = {}
    for pad in PADS:
        st = time.monotonic()
        if lineage.startswith("28-"):
            (tmp / "pad.s").write_text(
                f'.text\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n'
            )
            link = archive[key + "-" + pad]["cmd"][1]["argv"]
            link = [
                str(fixed.P / Path(v).name) if str(v).startswith("/") else v
                for v in link
            ]
            bench27.run(tmp, *link)
        else:
            bench27.link(tmp, int(pad))
        linked = time.monotonic()
        h = digest(tmp / "program")
        if pad in spec["prior"]:
            assert spec["prior"][pad] == h, (key, h, spec["prior"][pad])
        if lineage.startswith("29-"):
            assert h == guard if pad == "0" else h != guard
        dest = L / (key + "." + pad)
        if dest.exists():
            assert digest(dest) == h, dest
        else:
            shutil.copy(tmp / "program", dest)
        nm = bench27.run(tmp, "nm", "program")
        entry = int(
            next(s.split()[0] for s in nm.splitlines() if s.endswith(" T work")), 16
        )
        st2 = time.monotonic()
        bench27.validate(tmp, 3001)
        links[pad] = dict(link=linked - st, oracle=time.monotonic() - st2)
        entries[pad] = dict(binary=h, entry=entry)
    assert entries["0"]["entry"] % 64 != entries["32"]["entry"] % 64
    binding["placements"] = entries
    return binding, dict(
        gate=t1 - start,
        build=t2 - t1,
        guard=t3 - t2,
        caller=t4 - t3,
        pads=links,
        wall=time.monotonic() - start,
    )


def build():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    L.mkdir(parents=True, exist_ok=True)
    archive = read(FIX / "manifest.json")["cases"]
    bindings, costs = {}, {}
    start, cpu = time.monotonic(), search.cpu() + time.process_time()
    for key, worker in sources():
        with tempfile.TemporaryDirectory(dir=W) as d:
            b, c = capture(key, worker, Path(d), archive)
            bindings[key], costs[key] = b, c
            print(key, b["lineage"], b["width"], flush=True)
    assert len(bindings) == 34
    assert (
        len({v["binary"] for r in bindings.values() for v in r["placements"].values()})
        == 68
    )
    assert sum(len(v.get("nominations", [])) for v in bindings.values()) == 18
    elapsed = dict(
        wall=time.monotonic() - start,
        cpu=search.cpu() + time.process_time() - cpu,
        items=costs,
    )
    print(len(bindings), "workers rebuilt in", elapsed["wall"], "seconds")
    return bindings, elapsed


if __name__ == "__main__":
    rows, elapsed = build()
    if sys.argv[1:] == ["record"]:
        write(HERE / "manifest.json", rows)
        write(HERE / "costs.json", elapsed)
    else:
        recorded = read(HERE / "manifest.json")
        # Tool installation prefixes may differ. Retain all compiler names,
        # flags, source, object, link, caller, bitcode and witness identities.
        for report in (recorded, rows):
            for entry in report.values():
                for args in entry["compile"]:
                    args[0] = Path(args[0]).name
        assert recorded == rows
