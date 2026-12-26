"""GDB script for the local claim only."""
import gdb
import json

def reg(name):
    return int(gdb.parse_and_eval("$" + name)) & ((1 << 64) - 1)

def step(cmd):
    gdb.execute(cmd, to_string=True)

def sample():
    return dict(pc=reg("pc")-entry, i=reg("rax"), m=reg("rcx"), tail=reg("rdx"),
                end=reg("r8"), x=reg("rdi")-base, boundary=reg("rsi")-base,
                ymm=[[reg(f"ymm{r}.v4_int64[{i}]") for i in range(4)] for r in range(8)])

step("set pagination off")
step("set disable-randomization off")
step("tbreak *loaded")
step("run")
entry = int(gdb.parse_and_eval("entry"))
base = int(gdb.parse_and_eval("x"))
for off in (0x60,0x156):
    step(f"tbreak *{entry+off}")
step("continue")
out = dict(words=[int(gdb.parse_and_eval(f"x[{i}]")) for i in range(17)], header=sample())
step("continue")
if reg("pc") == entry+0x156:
    step("stepi")
    out["next"] = sample()
else:
    assert int(gdb.parse_and_eval("$_siginfo.si_signo")) == 11
    out["fault"] = [reg("pc")-entry, int(gdb.parse_and_eval("$_siginfo._sifields._sigfault.si_addr"))-base]
print("SAMPLE " + json.dumps(out))
