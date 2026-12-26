"""One template for the packed assembly discovery AD1, after frozen misses."""

from blocks import *


def adapt(record):
    obj = record["obj"]
    code = decode(obj)
    (rows,) = record["tables"]
    # Initial count, sum, zero source for blending and group-loop guard.
    start = code[8][0]
    lookup = code[4]
    match = re.fullmatch(r"\[rip\+(0x[0-9a-f]+)\]", lookup[-1][1])
    assert rows["pc"] == lookup[0] and match
    assert rows["base"] == lookup[1] + int(match[1], 0) and rows["base"] % 32 == 0
    assert rows["stores"][0]["width"] == 4
    required = [
        "mov rcx,rdx",
        "xor eax,eax",
        "vpxor ymm0,ymm0,ymm0",
        "vpxor ymm5,ymm5,ymm5",
        "lea r8," + lookup[-1][1],
        "cmp rsi,0x10",
        "jb " + hex(code[60][0]),
        "nop",
    ]
    for group in range(4):
        off = "" if group == 0 else "+" + hex(32 * group)
        # Per word the low predicate bit becomes the sign bit.
        # Blend zero/word by those signs, add into four modular totals.
        # Address byte 32*mask after copying the mask for the cursor.
        required += [
            f"vmovdqu ymm1,ymmwordptr[rdi{off}]",
            "vpsllq ymm2,ymm1,0x3f",
            "vmovmskpd edx,ymm2",
            "vblendvpd ymm3,ymm5,ymm1,ymm2",
            "vpaddq ymm0,ymm0,ymm3",
            "mov r9d,edx",
            "shl edx,5",
            "vmovdqa ymm4,ymmwordptr[r8+rdx]",
            "vpermd ymm4,ymm4,ymm1",
            "vmovdqu ymmwordptr[rcx+rax*8],ymm4",
            "popcnt r9d,r9d",
            "add rax,r9",
        ]
    required += [
        "add rdi,0x80",
        "sub rsi,0x10",
        "cmp rsi,0x10",
        "jae " + hex(start),
        "vextracti128 xmm1,ymm0,1",
        "vpaddq xmm0,xmm0,xmm1",
        "vpsrldq xmm1,xmm0,8",
        "vpaddq xmm0,xmm0,xmm1",
        "vmovq rdx,xmm0",
    ]
    for (_, _, op, args), want in zip(code[: len(required)], required, strict=True):
        assert (op + " " + ",".join(args)).strip() == want, want
    return len(required)


if __name__ == "__main__":
    r = read(D / "external.json.gz")["rows"]["AD1"]
    print(adapt(r), "matched instructions")
    mutated = bytes.fromhex(r["obj"]["code"])
    _, end, _, _ = decode(r["obj"])[9]
    pos = end - r["obj"]["entry"] - 1
    assert mutated[pos] == 63
    r["obj"]["code"] = (mutated[:pos] + bytes([62]) + mutated[pos + 1 :]).hex()
    try:
        adapt(r)
    except AssertionError as e:
        print("control rejected", str(e))
    else:
        raise ValueError("bad bit accepted")
