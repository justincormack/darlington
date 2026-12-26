"""Check the small set of stack operations in the actual nominated workers."""

from analyse28 import *


def frame(g):
    assert not g["external"]
    code = {int(k, 16): v for k, v in (
        x.split(": ", 1) for x in g["linked"].splitlines()
    )}
    pcs = list(code)
    after = dict(zip(pcs, pcs[1:]))
    depth = {}
    peak = 0
    todo = [(g["entry"], (), 0)]
    while todo:
        pc, calls, sp = todo.pop()
        assert 0 <= sp <= 4096
        if (pc, calls) in depth:
            assert depth[pc, calls] == sp
            continue
        depth[pc, calls] = sp
        peak = max(peak, sp)
        ins = code[pc]
        op = ins.split()[0]
        if op == "push":
            sp += 8
        elif op == "pop":
            assert ins != "pop rsp"
            sp -= 8
        elif op == "ret":
            assert ins == "ret"
            if calls:
                dest, original = calls[-1]
                assert sp == original + 8
                todo.append((dest, calls[:-1], original))
            else:
                assert sp == 0
            continue
        elif op.startswith("j") or op == "call":
            target = int(ins.split()[1], 16)
            if op == "call":
                todo.append((target, calls + ((after[pc], sp),), sp + 8))
                continue
            todo.append((target, calls, sp))
            if op == "jmp":
                continue
        elif ins in ("add rsp,0x18", "sub rsp,0x18"):
            sp += 24 if op == "sub" else -24
        elif "rsp" in ins:
            assert op == "mov" and "QWORD PTR [rsp" in ins
            offset = re.search(r"\[rsp([+-]0x[0-9a-f]+)?\]", ins)
            low = sp - int(offset[1] or "0", 0)
            assert low >= 8
            peak = max(peak, low)
        else:
            assert not re.search(r"\b(?:spl|esp|sp|enter|leave|pushf|popf)\b", ins)
        todo.append((after[pc], calls, sp))
    assert set(pc for pc, _ in depth) == set(code)
    return peak


def stack_access():
    peaks = [
        frame(artifact(d["session"] + "/" + str(d["limit"]), reg, pad))
        for d in delivery_table()
        for reg in REGIMES
        for pad in PADS
    ]
    assert max(peaks) <= 4096
    return max(peaks)


if __name__ == "__main__":
    print(stack_access())
