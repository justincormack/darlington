"""Match concrete entry, transition, exit and return states to the evaluator map."""

import functools
import json
import os
import struct
import subprocess
import sys
import time

from corpus import HERE, L, sha, digest, read, write, search

sys.path.insert(0, str(HERE.parent / "roles"))
from hints import inspect

MASK = (1 << 64) - 1
HANDOFF = {"06d72e", "a52017", "f7bb13", "0aa52f", "d47fed", "e5a6a2"}


def inputs():
    roles = read(HERE.parent / "roles/roles.json")
    tables = read(HERE.parent / "data/tables.json.gz")["bindings"]
    for key, rec in read(HERE / "manifest.json").items():
        for pad, link in rec["placements"].items():
            path = L / f"{key}.{pad}"
            h = roles[path.name]
            assert link["binary"] == digest(path) == h["binary"]
            table = tables[path.name]
            assert table["binary"] == h["binary"] and table["table"] == h["table"]
            assert table["bytes"] == rec["width"]
            header, back, asm = inspect(path)
            assert (header, back) == (h["header"], h["back"])
            exit_pc = min(p for p in asm if p > back)
            step = 4 * sum(
                s.startswith("vpermd ") for p, s in asm.items() if header <= p <= back
            )
            assert step in (4, 8, 12, 16, 24, 32)
            seed = 3104 if pad == "0" else 3196
            yield path, dict(
                **h,
                entry=link["entry"],
                k=step,
                width=rec["width"],
                table_id=table["data"],
                handoff=key in HANDOFF,
                exit=exit_pc,
                seed=seed,
            )


def run(path, mapping):
    p = subprocess.run(
        ["gdb", "-q", "-batch", "-nx", str(path), "-ex", "source sample.py"],
        cwd=HERE,
        env=dict(os.environ, TRACE_MAP=json.dumps(mapping)),
        capture_output=True,
        text=True,
        timeout=10,
    )
    records = [s[8:] for s in p.stdout.splitlines() if s.startswith("TRACE30 ")]
    assert p.returncode == 0 and len(records) == 1, (p.stdout, p.stderr)
    return json.loads(records[0])


@functools.cache
def first_trial(seed):
    # First large call in the unmodified driver, using its deterministic input rule.
    assert seed % 4 == 0
    state = seed

    def draw():
        nonlocal state
        state ^= (state << 13) & MASK
        state ^= state >> 7
        state ^= (state << 17) & MASK
        return state

    return [(draw() & ~1) | (draw() % 100 < 50) for _ in range(32768 + seed % 31)]


def hash_words(words):
    return sha(struct.pack(f"<{len(words)}Q", *words))


def check(q, obs):
    n, k = obs["n"], q["k"]
    assert obs["seed"] == q["seed"]
    data = first_trial(obs["seed"])
    assert n == len(data) and obs["xs"] == hash_words(data)
    result = [v for v in data if v % 2]
    assert obs["count"] == len(result)
    assert obs["total"] == sum(result) & MASK
    assert obs["output"] == hash_words(result)
    for i, s in zip([0, k, 2 * k, n // k * k], obs["steps"], strict=True):
        assert s["done"] == i
        assert "r" + s["table"] == q["table_id"]
        assert s["pc"] == (q["header"] if i + k <= n else q["exit"])
        committed = [v for v in data[:i] if v % 2]
        assert s["count"] == len(committed) and s["before"] == hash_words(committed)
        if q["handoff"] and i + k > n:
            assert s["r10"] == i
        assert s["sp"] == obs["steps"][0]["sp"]
        exp = {
            "input": 0,
            "output": 0,
            "input+i": 8 * i,
            "input+i+28": 8 * (i + 28),
            "input+i+4": 8 * (i + 4),
            "i": i,
            "i/4": i // 4,
            "n": n,
            "c": len(committed),
            "n-i": n - i,
            "n-i-12": (n - i - 12) & MASK,
            "n-4": n - 4,
            "n%4": n % 4,
            "n%16": n % 16,
            "table": q["table"],
            "floor(n/16)*16": n // 16 * 16,
            "floor(n/4)*4": n // 4 * 4,
            "floor(n/8)*2": n // 8 * 2,
            "floor((n-i)/8)*2": (n - i) // 8 * 2,
            "floor((n-i)/32)": (n - i) // 32,
            "floor((n-i)/4)": (n - i) // 4,
            "floor((n-i)/16)": (n - i) // 16,
            "zero": [0] * 4,
        }
        total = 0
        for r, role in q["roles"].items():
            v = s["regs"][r]
            if role == "sum":
                total += sum(v)
            else:
                assert v == exp[role], (r, role, v, exp[role], i, n)
        assert (total - sum(committed)) & MASK == 0


def collect(mode, challenge=False):
    archive = HERE / ("zero_full.json.gz" if challenge else "observations.json.gz")
    if challenge:
        data = first_trial(9968)
        assert [v % 2 for v in data[:8]] == [0] * 4 + [1] * 4
        assert len(data) % 4 == 1
    expected = read(archive) if mode != "record" else {}
    items = {}
    start, cpu = time.monotonic(), search.cpu() + time.process_time()
    for path, q in inputs():
        st = time.monotonic()
        if challenge:
            q["seed"] = 9968
        name = path.name
        print(name, end=" ", flush=True)
        obs = expected["cases"][name]["obs"] if mode == "audit" else run(path, q)
        check(q, obs)
        if expected:
            assert expected["cases"][name]["q"] == q
            assert expected["cases"][name]["obs"] == obs
        items[name] = dict(q=q, obs=obs, wall=time.monotonic() - st)
    assert len(items) == 68
    elapsed = dict(
        wall=time.monotonic() - start, cpu=search.cpu() + time.process_time() - cpu
    )
    print(elapsed)
    if mode == "record":
        version = subprocess.check_output(["gdb", "--version"], text=True).splitlines()[
            0
        ]
        write(
            archive,
            dict(
                **elapsed, gdb=version, cases=items, sampler=digest(HERE / "sample.py")
            ),
        )
    else:
        assert expected["sampler"] == digest(HERE / "sample.py")


if __name__ == "__main__":
    if sys.argv[1:] == ["challenge"]:
        collect("record", challenge=True)
    else:
        mode = sys.argv[1] if len(sys.argv) > 1 else "audit"
        assert mode in ("audit", "record", "fresh")
        collect(mode)
        if mode != "record":
            collect(mode, challenge=True)
