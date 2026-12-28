"""Whole-response oracle, including old suffixes, in-place inputs and both errors."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import struct
import subprocess

if not __debug__:
    raise RuntimeError("assertions required")

B = 1 << 64
M = B * B
EDGE = [0, 1, 2, B // 2, B - 1, B, B + 1, M // 2, M - B, M - 1]
rng = random.Random(3602)


def words(n):
    return [n % B, (n % M) // B]


def length(n):
    return ((n % M).bit_length() + 63) // 64


def finish(n, cap, old):
    count = length(n)
    if cap > 2:
        return 255, old
    if count > cap:
        return 254, old
    return count, words(n)[:count] + old[count:]


def requests():
    for x, a, cap in product(EDGE, EDGE, [0, 1, 2, 3, B - 1]):
        for b, c in [(0, 0), (1, B - 1), (M - 1, M - 1), (B, 0)]:
            yield x, a, b, c, cap
    for _ in range(8000):
        x, a, b, c = [rng.getrandbits(rng.choice((0, 1, 64, 128))) for _ in range(4)]
        yield x, a, b, c, rng.choice((0, 1, 2, rng.getrandbits(64)))


cases = bytearray()
expected = bytearray()
adapters = [Counter(), Counter()]
for x, a, b, c, cap in requests():
    old = words(rng.getrandbits(128))
    data = words(x) + words(a) + words(b) + words(c)
    cases.extend(struct.pack('<11Q', *data, cap, *old))
    y = a*x*x + b*x + c
    p, po = finish(y, cap, old)
    s, so = finish(x + a, cap, old)
    t, inplace = finish(x + a, cap, data)
    adapters[0][p] += 1
    adapters[1][s] += 1
    expected.extend(struct.pack('<27Q', length(x), 1 + (x > a) - (x < a),
                                *words(x + a), *words(x - a), *words(x*a),
                                *words(x*a + b), *words(y), p, s, t, *po, *so, *inplace))
print("seed", 3602, "requests", len(cases)//88, "sha256", sha256(cases).hexdigest())
print("client and addition status histograms", adapters)
for target, arm in product(('amd64', 'arm64'), ('rust', 'asm')):
    exe = Path('build')/target/arm
    prefix = ['qemu-aarch64', '-cpu', 'cortex-a53', '-L', '/usr/aarch64-linux-gnu'] if target == 'arm64' else []
    result = subprocess.check_output(prefix + [exe], input=cases)
    assert len(result) == len(expected)
    if result != expected:
        offset = next(i for i,(v,w) in enumerate(zip(result, expected)) if v != w)
        raise AssertionError((exe, 'case', offset//216, 'word', offset%216//8))
    print(exe, sha256(exe.read_bytes()).hexdigest(), 'PASS', sha256(result).hexdigest())
