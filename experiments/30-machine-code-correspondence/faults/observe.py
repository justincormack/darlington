"""One concrete witness, running in GDB against unmodified caller arguments."""

import json
import os
import struct

import gdb

case = json.loads(os.environ["PAIR30"])
hint = case["hint"]
roles = hint["roles"]
k = case["k"]


def cmd(s):
    return gdb.execute(s, to_string=True)


def reg(name):
    return int(gdb.parse_and_eval("$" + name)) % (1 << 64)


def words(addr, n):
    if not n:
        return []
    data = gdb.selected_inferior().read_memory(addr, n * 8)
    return list(struct.unpack("<%dQ" % n, data))


def stop(addr):
    cmd(f"tbreak *{addr}")
    cmd("continue")
    assert reg("rip") == addr


def registers():
    out = {}
    for name, role in roles.items():
        if name.startswith("ymm"):
            val = [reg(f"{name}.v4_int64[{i}]") for i in range(4)]
        elif role.startswith("input"):
            val = reg(name) - x
        elif role == "output":
            val = reg(name) - buf
        else:
            val = reg(name)
        out[name] = val
    if case["parent"] == "06d72e":
        out["handoff"] = reg("r10")
    return out


cmd("set disable-randomization off")
cmd("set pagination off")
length = case["length"]
cmd("tbreak *work" + (f" if $rsi == {length}" if length else ""))
cmd("run " + case["args"])
assert reg("rip") == int(gdb.parse_and_eval("(unsigned long)work"))
n = reg("rsi")
assert not length or n == length
x = reg("rdi")
buf = reg("rdx")
ret, = words(reg("rsp"), 1)
kind = case["point"]
data = dict(n=n, words=words(x, min(n, k * case["steps"])))
if kind == "return":
    stop(ret)
    data.update(count=reg("rax"), sum=reg("rdx"), out=words(buf, reg("rax")))
else:
    stop(hint["header"])
    if kind == "header":
        data.update(regs=registers())
    else:
        for _ in range(case["steps"]):
            stop(hint["back"])
        data.update(regs=registers(), flags=reg("eflags") & 65)
        if kind == "before":
            data["preceding"] = words(buf-8, 1)[0] >> 56
        data["out"] = words(buf, len(data["words"]))
        cmd("si")
        data["successor"] = reg("rip")
print("PAIR30 " + json.dumps(data, sort_keys=True))
