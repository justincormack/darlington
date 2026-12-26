"""Capture concrete boundary states via GDB and independently replay against candidate roles."""

import ast
import gzip
import hashlib
import json
import operator
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time


MASK = (1 << 64) - 1
SIZES = [0, 2, 17, 34, 75]


def sample(gdb):
    def go(cmd):
        gdb.execute(cmd, to_string=True)

    def val(expr):
        return int(gdb.parse_and_eval(expr)) & MASK

    def mem(address, count, kind):
        fmt = f"<{count}{kind}"
        size = struct.calcsize(fmt)
        data = gdb.selected_inferior().read_memory(address, size) if size else b""
        return struct.unpack(fmt, data)

    case = json.loads(os.environ["TRACE31"])
    headers = case["headers"]
    index = case["op"] == "bitmap"
    go("set pagination off")
    go("set disable-randomization off")
    go("tbreak *loaded31")
    go("run")
    assert val("$pc") == val("&loaded31")
    entry = val("entry31")
    for offset in {0, *map(int, headers)}:
        go(f"break *{entry + offset}")
    calls = []
    ret = None
    for n in SIZES:
        go("continue")
        assert val("$pc") == entry and val("$rsi") == n
        x = val("$rdi")
        y = val("$rdx") if index else 0
        assert x == val("&xs") and (not index or y == val("&index_out"))
        if ret is None:
            ret, = mem(val("$rsp"), 1, "Q")
            go(f"break *{ret}")
        assert mem(val("$rsp"), 1, "Q") == (ret,)
        words = mem(x, n, "Q")
        stops = []
        while val("$pc") != ret:
            offset = str(val("$pc") - entry)
            if offset in headers:
                names = headers[offset]["regs"]
                assert all(re.fullmatch(r"r(ax|bx|cx|dx|si|di|bp|sp|[89]|1[0-5])", r) for r in names)
                regs = {r: val("$" + r) for r in names}
                stops.append(dict(offset=offset, regs=regs,
                                  scratch=mem(y, n+1, "I") if index else []))
            else:
                assert offset == "0" and not stops
            assert len(stops) < 1024
            go("continue")
        calls.append(dict(n=n, x=x, y=y, words=words, stops=stops,
                          unchanged=mem(x, n, "Q") == words,
                          output=mem(y, n+1, "I") if index else val("$rax")))
    go("continue")
    assert val("$_exitcode") == 0
    print("TRACE31 " + json.dumps(dict(entry=entry, calls=calls)))


def evaluate(node, names):
    if isinstance(node, ast.Name):
        return names[node.id]
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -evaluate(node.operand, names)
    if isinstance(node, ast.BinOp):
        op = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
              ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}[type(node.op)]
        return op(evaluate(node.left, names), evaluate(node.right, names))
    raise ValueError(ast.dump(node))


def match(case, obs):
    """Keep every witness. For repeated visits require a consistent step sequence."""
    headers = case["headers"]
    bitmap = case["op"] == "bitmap"
    seen, errors, unknown, results = set(), [], [], []
    assert [r["n"] for r in obs["calls"]] == SIZES
    state = int(case["pad"]) + 31
    for call in obs["calls"]:
        n, xs = call["n"], call["words"]
        assert n == len(xs)
        for w in xs:
            state ^= (state << 13) & MASK
            state ^= state >> 7
            state ^= (state << 17) & MASK
            assert w == state
        items = xs if bitmap else [a ^ b for a, b in zip(xs, xs[1:])]
        m = len(items)
        prefix = [0]
        for w in items:
            prefix.append(prefix[-1] + w.bit_count())
        if call["output"] != (prefix if bitmap else prefix[-1]) or not call["unchanged"]:
            errors.append([n, "return"])
        prev, prev_header = None, None
        for t, stop in enumerate(call["stops"]):
            pc = stop["offset"]
            seen.add(pc)
            h = headers[pc]
            k = h["k"]
            assert isinstance(k, int) and k > 0
            regs = stop["regs"]
            assert set(h["regs"]) == set(regs)
            acc = [regs[r] for r, role in h["regs"].items() if role == "sum"]
            witnesses = []
            try:
                exprs = {r: ast.parse(role, mode="eval").body for r, role in h["regs"].items()
                         if role not in ("word", "sum")}
                for i in range(m - k + 1):
                    if acc and sum(acc) & MASK != prefix[i]:
                        continue
                    if bitmap and stop["scratch"][:i+1] != prefix[:i+1]:
                        continue
                    if any(regs[r] != xs[i] for r, role in h["regs"].items() if role == "word"):
                        continue
                    names = dict(x=call["x"], y=call["y"], n=n, m=m, i=i)
                    if all(regs[r] == evaluate(expr, names) & MASK for r, expr in exprs.items()):
                        witnesses.append(i)
            except (SyntaxError, ValueError, KeyError, ArithmeticError) as exc:
                unknown.append([n, pc, t, str(exc)])
                prev_header = None
                results.append(None)
                continue
            if not witnesses:
                errors.append([n, pc, t, "no matching progress"])
            elif pc == prev_header and prev:
                consistent = [i for i in witnesses if i-k in prev]
                if not consistent:
                    errors.append([n, pc, t, "step disagreement"])
                else:
                    witnesses = consistent
            prev, prev_header = witnesses, pc
            results.append(witnesses)
    return dict(steps=len(results), errors=errors, unknown=unknown, witnesses=results,
                unhit=sorted(set(headers)-seen))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect():
    here = Path(__file__).resolve().parent
    work = here.parents[1] / ".lake/e31"
    data = here / "data"
    cases = json.loads((data / "trace-input.json").read_text())
    audit = sys.argv[1:] == ["audit"]
    records = data / "trace.json.gz"
    summary_path = data / "trace-summary.json"
    start, cpu = time.monotonic(), time.process_time()
    if audit:
        archive = json.loads(gzip.decompress(records.read_bytes()))
        assert cases == [item["case"] for item in archive["items"]]
    else:
        assert len(sys.argv) == 1
        subprocess.run(["gcc", "-O1", "-g", "-no-pie", "trace.c", "-ldl", "-o", work/"trace"],
                       cwd=here, check=True)
        version = subprocess.check_output(["gdb", "--version"], text=True).splitlines()[0]
        archive = dict(gdb=version, items=[], driver=sha(work/"trace"))
    for name in ("trace.c", "trace.py"):
        assert archive.setdefault(name, sha(here / name)) == sha(here / name)
    summary = []
    for j, case in enumerate(cases):
        key, pad = case["key"], case["pad"]
        binary = work / key / f"{pad}.so"
        if not audit:
            begin = time.monotonic()
            run = subprocess.run(["gdb", "-q", "-nx", "-batch", "-ex", "source trace.py",
                                  "--args", work/"trace", binary, case["op"], str(pad)],
                                 cwd=here, text=True, capture_output=True, timeout=30,
                                 env=dict(os.environ, TRACE31=json.dumps(case)))
            rows = [s[8:] for s in run.stdout.splitlines() if s.startswith("TRACE31 ")]
            assert run.returncode == 0 and len(rows) == 1, (key, run.stdout, run.stderr)
            archive["items"].append(dict(case=case, binary=sha(binary), obs=json.loads(rows[0]),
                                         wall=time.monotonic()-begin))
        item = archive["items"][j]
        assert item["binary"] == sha(binary)
        result = match(case, item["obs"])
        assert item.setdefault("witnesses", result["witnesses"]) == result.pop("witnesses")
        summary.append(dict(key=key, pad=pad, **result))
        print(summary[-1], flush=True)
    if audit:
        assert json.loads(summary_path.read_text()) == summary
    else:
        archive.update(wall=time.monotonic()-start, cpu=time.process_time()-cpu,
                       child_cpu=sum(os.times()[2:4]))
        records.write_bytes(gzip.compress(json.dumps(archive, sort_keys=True).encode(), mtime=0))
        summary_path.write_text(json.dumps(summary, indent=1)+"\n")


if "gdb" in sys.modules:
    sample(sys.modules["gdb"])
elif __name__ == "__main__":
    collect()
