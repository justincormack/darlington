"""Address-independent approximation of the reachable compiled computation on x86-64."""

from common import *


def graph(d):
    def call(*args):
        return sp.check_output([*args, "bench"], text=True, cwd=d)

    symbols = {}
    for l in call("nm", "-SnC").splitlines():
        a = l.split(None, 3)
        if len(a) == 4 and a[2] in "Tt" and int(a[1], 16):
            symbols[int(a[0], 16)] = (int(a[1], 16), a[3])
    root = next(i for i, (n, name) in symbols.items() if name == "worker")
    rel = {}
    for l in call("readelf", "-rW").splitlines():
        a = l.split()
        if len(a) == 4 and a[2] == "R_X86_64_RELATIVE":
            rel[int(a[0], 16)] = int(a[3], 16)
    ro = next(
        l.split() for l in call("readelf", "-SW").splitlines() if " .rodata " in l
    )
    base, off, size = [int(k, 16) for k in ro[3:6]]
    blob = (d / "bench").read_bytes()
    # Candidate and specialised generic code. Follow allocation and standard
    # library calls only as far as the named runtime boundary.
    code = {
        a
        for a, (_, s) in symbols.items()
        if "engine::" in s
        or s == "worker"
        or (a <= root and ("alloc::" in s or "core::" in s or "hashbrown::" in s))
    }
    lo = min(code)
    hi = max(a + symbols[a][0] for a in code)
    out = call(
        "objdump",
        "-d",
        "--no-show-raw-insn",
        "-Mintel",
        f"--start-address={lo}",
        f"--stop-address={hi}",
    )
    ins = {}
    start = None
    for l in out.splitlines():
        if l.endswith(">:"):
            start = int(l.split()[0], 16)
            ins[start] = []
        elif start in code and (m := re.match(r"\s*([0-9a-f]+):\s+(.+)", l)):
            if int(m[1], 16) < start + symbols[start][0]:
                ins[start].append(" ".join(m[2].split()))
    q = [root]
    normalized = []
    indirect = []
    boundary = set()
    for a in q:
        body = []
        for asm in ins[a]:
            if m := re.search(r"\b([0-9a-f]+) <([^>]+)>", asm):
                addr = int(m[1], 16)
                target = rel.get(addr, addr)
                if a <= target < a + symbols[a][0]:
                    name = "local+" + str(target - a)
                elif target in code:
                    if target not in q:
                        q.append(target)
                    name = "f" + str(q.index(target))
                elif target in symbols:
                    name = symbols[target][1]
                    boundary.add(name)
                elif base <= addr < base + size:
                    n = {
                        "BYTE": 1,
                        "WORD": 2,
                        "DWORD": 4,
                        "QWORD": 8,
                        "XMMWORD": 16,
                        "YMMWORD": 32,
                        "ZMMWORD": 64,
                    }.get(asm.split(" PTR ")[0].split(",")[-1].split()[-1], 8)
                    pos = off + addr - base
                    name = "data:" + blob[pos : pos + n].hex()
                else:
                    name = m[2].split("+")[0]
                asm = asm[: m.start(1)] + name
                asm = re.sub(r"\[rip[+-]0x[0-9a-f]+\]", "[rip]", asm)
            elif asm.startswith(("call ", "jmp ")):
                indirect.append(asm)
            body.append(asm)
        assert body
        normalized.append(body)
    return dict(
        hash=sha(repr(normalized)),
        root=root,
        bytes=sum(symbols[a][0] for a in q),
        rootHash=sha(repr(normalized[0])),
        functions=len(q),
        indirect=sorted(set(indirect)),
        boundary=sorted(boundary),
        instructions=sum(map(len, normalized)),
        vector=sum("ymm" in a or "zmm" in a for l in normalized for a in l),
        calls=sum(a.startswith("call ") for l in normalized for a in l),
    )


if __name__ == "__main__":
    print(graph(WORK / "test"))
