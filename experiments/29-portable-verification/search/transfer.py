"""Post-reserve coverage probe. Fixed-case checkers unchanged, no effect on selection."""

from audit import *

sys.path[:0] = [str(ROOT.parent / "compact"), str(ROOT.parent / "native")]
import stack, blocks, elftools


def evaluate(data):
    rows = {}
    started, c = time.monotonic(), time.process_time()
    for i, z in sorted(data["results"].items()):
        for pad, g in z["links"].items():
            h = g["binary"]
            path = MEASURE / i / pad / "program"
            assert sha(path.read_bytes()) == h
            if h in rows:
                continue
            st = time.monotonic()
            cert = stack.certificate(path)
            r = dict(
                cert=cert,
                static=stack.assess(path, cert, 4096),
                stackWall=time.monotonic() - st,
            )
            w = tablerows(g) if i.startswith("compact") else ""
            if w:
                st = time.monotonic()
                try:
                    obj = blocks.extract(path.read_bytes())
                    assert obj["binary"] == h
                    r["proof"] = blocks.check(obj, "packed" if w == 1 else "dword")
                    r["block"] = "covered"
                except (
                    AssertionError,
                    KeyError,
                    ValueError,
                    StopIteration,
                    IndexError,
                ) as e:
                    r["block"] = "unknown"
                    r["reason"] = repr(e)
                r["width"] = w
                r["blockWall"] = time.monotonic() - st
            rows[h] = r
    return dict(
        rows=rows,
        wall=time.monotonic() - started,
        cpu=time.process_time() - c,
        stack=sha(Path(stack.__file__).read_bytes()),
        blocks=sha(Path(blocks.__file__).read_bytes()),
        elftools=elftools.__version__,
    )


if __name__ == "__main__":
    path = DATA / "transfer.json.gz"
    d = read(DATA / "reserve.json.gz")
    if "run" in sys.argv:
        write(path, evaluate(d))
    result = read(path)
    expected = {g["binary"] for z in d["results"].values() for g in z["links"].values()}
    assert set(result["rows"]) == expected
    assert all(r["cert"]["binding"]["binary"] == h for h, r in result["rows"].items())
    print("static", Counter(r["static"] for r in result["rows"].values()))
    print("block", Counter(r.get("block") for r in result["rows"].values()))
    print("times", result["wall"], result["cpu"])
    print(
        "stacks",
        Counter(
            (
                r["cert"]["residues"][0].get("reason"),
                r["cert"]["residues"][0].get("peak"),
            )
            for r in result["rows"].values()
        ),
    )
