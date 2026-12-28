"""One batch for the native harness, then untimed boundary cases."""
import random
import struct

N = 4096
MASK = (1 << 128) - 1

def case(x, a, b, c):
    # Natural coefficient sum, reduced only after evaluation.
    y = c + b*x + a*x**2
    values = (x, a, b, c, x+a, x-a, x*a, y, x*a+b)
    return (b''.join((v & MASK).to_bytes(16, 'little') for v in values)
            + struct.pack('<QQ', (x.bit_length()+63)//64, 1+(x>a)-(x<a)))

def edges():
    values = [0, 1, 2, 3, (1<<63), (1<<64)-1, 1<<64, (1<<64)+1,
              1<<127, MASK-1, MASK]
    for x in values:
        for a in values:
            yield case(x, a, MASK, 1)
            yield case(x, a, 0, 0)
            yield case(x, 0, 0, a)

def workload(seed, small):
    rng = random.Random(seed)
    rows = [case(rng.getrandbits(1), *(rng.getrandbits(16) for _ in range(3)))
            for _ in range(small)]
    rows.extend(case(*(rng.getrandbits(128) for _ in range(4)))
                for _ in range(N-small))
    rng.shuffle(rows)
    return b''.join(rows) + b''.join(edges())
