"""Run in GDB against the public E31 trace driver."""
import gdb
import json

def reg(name):
    return int(gdb.parse_and_eval("$" + name)) & ((1 << 64) - 1)

def step(cmd):
    gdb.execute(cmd, to_string=True)

step("set pagination off")
step("set disable-randomization off")
step("tbreak *loaded31")
step("run")
entry = int(gdb.parse_and_eval("entry31"))
for pc in [0x60, 0x156, 0x15c, 0x197, 0x1c1]:
    step(f"break *{entry + pc}")
stops = []
for n in [2, 17, 34, 75]:
    end = (n-1) & ~15
    words = None
    pcs = [pc for _ in range(end//16) for pc in [0x60, 0x156]]
    if end:
        pcs.append(0x15c)
    if n-1 != end:
        pcs.append(0x197)
    for pc in pcs + [0x1c1]:
        step("continue")
        assert reg("pc") == entry + pc
        base = int(gdb.parse_and_eval("&xs"))
        if words is None:
            words = [int(gdb.parse_and_eval(f"xs[{i}]")) for i in range(n)]
        regs = {r: reg(r) for r in "rdi rsi rax rcx rdx r8 r9 eflags".split()}
        ymm = [[reg(f"ymm{r}.v4_int64[{i}]") for i in range(4)] for r in range(8)]
        stops.append(dict(n=n, pc=hex(pc), base=base, regs=regs, ymm=ymm,
                          words=words if pc == 0x1c1 else []))
step("continue")
assert int(gdb.parse_and_eval("$_exitcode")) == 0
print("STOPS " + json.dumps(stops))
