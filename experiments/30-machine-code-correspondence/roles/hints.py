import subprocess as sp, re, hashlib, json, time, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = ROOT.parents[2] / ".lake/e30"


def inspect(path):
    asm = sp.check_output(
        [
            "objdump",
            "-M",
            "intel",
            "-d",
            "--disassemble=work",
            "--no-show-raw-insn",
            path,
        ],
        text=True,
    )
    code = {}
    candidates = []
    for line in asm.splitlines():
        m = re.match(r"^\s*([0-9a-f]+):\s+(.*)", line)
        if not m:
            continue
        pc = int(m[1], 16)
        op = " ".join(m[2].split())
        code[pc] = op
        m = re.match("j[a-z]+ ([0-9a-f]+)", op)
        if m and int(m[1], 16) < pc:
            start = int(m[1], 16)
            c = sum(
                o.startswith(("vperm", "vpmovzxbd"))
                for p, o in code.items()
                if start <= p <= pc
            )
            if c:
                candidates.append((c, start, pc))
    if not candidates:
        print("MISSING", path)
        return
    _, start, back = max(candidates)
    return start, back, code


# Hand annotations from the main loop and its surrounding instructions.
# All offsets on input and output roles are WORD offsets.
def roles(key):
    base = dict(rdi="input", rsi="n", rdx="output", rax="c", ymm0="zero", ymm1="sum")
    pointer = dict(base, rdi="input+i", rsi="n-i", r8="table")
    idx = dict(base, r8="i", rcx="table")
    flip = dict(base, ymm0="sum", ymm1="zero")
    if key in ["packed", "dword"]:
        return dict(idx, r9="table", rcx="floor(n/16)*16")
    if key == "AD1":
        return dict(
            rdi="input+i",
            rcx="output",
            rax="c",
            rsi="n-i",
            r8="table",
            ymm0="sum",
            ymm5="zero",
        )
    if key == "AD2":
        return dict(
            rdi="input+i",
            rdx="output",
            rax="c",
            rsi="n",
            rcx="table",
            r9="floor((n-i)/16)",
            ymm4="sum",
            ymm5="sum",
            ymm7="zero",
        )
    if key == "AD3":
        return dict(
            rdi="input+i", rcx="output", rax="c", rsi="n-i", r8="table", ymm7="sum"
        )
    if key.startswith("MD"):
        return dict(
            rdi="input",
            rdx="output",
            rsi="n",
            r8="floor(n/4)*4",
            r9="n-4",
            rcx="i",
            r10="floor((n-i)/8)*2",
            rax="c",
            r11="table",
            ymm0="zero",
            ymm2="zero",
            ymm1="sum",
        )
    if key.startswith("HD") or key in ["6ebb06", "f9c282"]:
        return idx
    if key in ["5579a2", "9b9a40", "fc4c52", "d2073d", "fdd5d7"]:
        return dict(idx, rax="floor(n/16)*16", r9="c")
    if key in ["06d72e", "a52017", "f7bb13"]:
        return dict(flip, rax="table", rcx="i", r8="c")
    if key in ["0aa52f", "d47fed", "e5a6a2"]:
        return dict(base, rax="table", rcx="i", r8="c")
    if key in ["08ebdd", "09f6b5", "0c4b48", "47351a", "920188", "a39d89"]:
        return dict(base, rax="table", r8="i", r9="c")
    if key == "cc9a50":
        return dict(base, r8="input+i+28", rcx="floor((n-i)/32)", r9="table")
    if key == "f261bc":
        return dict(flip, r9="input+i+4", rcx="floor(n/8)*2", r8="i/4", r10="table")
    if key == "b14b0b":
        return pointer
    if key == "4fe907":
        return dict(pointer, rcx="floor((n-i)/4)", rsi="n%4")
    if key == "9b05d2":
        return dict(pointer, r9="floor((n-i)/16)", rsi="n%16")
    if key == "9874dd":
        return dict(base, rdi="input+i", rsi="n-i-12", rcx="table")
    raise ValueError(key)


def hint(path):
    header, back, code = inspect(path)
    live = roles(path.stem)
    (reg,) = [k for k, v in live.items() if v == "table"]
    (table,) = [
        int(m[1], 16)
        for p, o in code.items()
        if p < header and (m := re.match("lea " + reg + r",\[rip.*?# ([0-9a-f]+)", o))
    ]
    return dict(header=header, back=back, table=table, roles=live)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def emit():
    out = W / "hints"
    out.mkdir(exist_ok=True)
    records = {}
    for path in sorted((W / "links").glob("*.*")):
        if path.suffix not in (".0", ".32"):
            continue
        h = hint(path)
        b = json.dumps(h, sort_keys=True).encode() + b"\n"
        (out / path.name).write_bytes(b)
        records[path.name] = dict(binary=sha(path.read_bytes()), sidecar=sha(b), **h)
    assert len(records) == 68
    content = json.dumps(records, indent=2, sort_keys=True) + "\n"
    if "--record" in sys.argv:
        (ROOT / "roles.json").write_text(content)
    assert content == (ROOT / "roles.json").read_text()


if __name__ == "__main__":
    t = time.monotonic()
    emit()
    print("Sidecars in", time.monotonic() - t, "s")
