"""Executed inside GDB. Stop only in the first large call from driver.c."""

import hashlib
import json
import os
import struct

import gdb


def cmd(s):
    return gdb.execute(s, to_string=True)


def word(expr):
    return int(gdb.parse_and_eval(expr)) % (1 << 64)


def words(address, count):
    if not count:
        return ()
    raw = gdb.selected_inferior().read_memory(address, 8 * count)
    return struct.unpack("<%dQ" % count, raw)


def digest(values):
    return hashlib.sha256(struct.pack("<%dQ" % len(values), *values)).hexdigest()


def stop(pc):
    cmd(f"tbreak *{pc}")
    cmd("continue")
    assert word("$rip") == pc


def collect():
    mapping = json.loads(os.environ["TRACE_MAP"])
    cmd("set disable-randomization off")
    cmd("set pagination off")
    cmd("tbreak *work")
    seed = mapping["seed"]
    cmd(f"run 1 {seed}")
    assert word("$rip") == mapping["entry"]
    stack = word("$rsp")
    (ret,) = words(stack, 1)
    n = word("$rsi")
    xs, out = word("$rdi"), word("$rdx")
    data = words(xs, n)
    expected = [v for v in data if v % 2]
    steps = []

    def snapshot(pc, done):
        stop(pc)
        committed = [v for v in data[:done] if v % 2]
        observed = words(out, len(committed))
        assert list(observed) == committed
        registers = {}
        for reg, role in mapping["roles"].items():
            if reg.startswith("ymm"):
                registers[reg] = [word("$" + reg + f".v4_int64[{i}]") for i in range(4)]
            elif role.startswith("input"):
                registers[reg] = word("$" + reg) - xs
            elif role == "output":
                registers[reg] = word("$" + reg) - out
            else:
                registers[reg] = word("$" + reg)
        (table_reg,) = [
            reg for reg, role in mapping["roles"].items() if role == "table"
        ]
        table_data = words(registers[table_reg], 16 * mapping["width"])
        steps.append(
            dict(
                pc=pc,
                done=done,
                count=len(committed),
                before=digest(observed),
                regs=registers,
                table=digest(table_data),
                r10=word("$r10") if mapping["handoff"] else None,
                sp=word("$rsp") - stack,
            )
        )

    k = mapping["k"]
    for done in (0, k, 2 * k):
        snapshot(mapping["header"], done)
    snapshot(mapping["exit"], n // k * k)
    stop(ret)
    count = word("$rax")
    assert count == len(expected) and words(out, count) == tuple(expected)
    assert word("$rdx") == sum(expected) % (1 << 64)
    assert word("$rsp") == stack + 8
    result = dict(
        seed=seed,
        n=n,
        xs=digest(data),
        steps=steps,
        ret=ret,
        count=count,
        output=digest(expected),
        total=word("$rdx"),
    )
    cmd("continue")
    assert word("$_exitcode") == 0
    print("TRACE30 " + json.dumps(result, sort_keys=True))


collect()
