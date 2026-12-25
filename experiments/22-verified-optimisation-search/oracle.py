"""Independent Python list models for the pilot inputs, outputs and snapshots."""
MASK = (1 << 64) - 1
CAPS = ((1,8,32,128), (0,1,2,7,8,9), (3,15,17,31,33), (63,64,65,127,128,129))


def compact(k, seed, small):
    pattern = k // 2
    if small:
        base = [0, 0xffffffff, 0xfffffffe, 0xfffffffe, 2, 0x80000000, 1]
        xs = [base[(i+seed)%7] for i in range(seed%18)]
        t = [0, 1, 0x80000000, 0xffffffff][seed//18%4]
    else:
        n = 251+seed%11 if pattern == 4 else 32765+seed%7
        t = [0x08000000, 0x80000000, 0x80000000, 0xf8000000, 0x80000000][pattern]
        xs = []
        v = seed
        for i in range(n):
            v = (1664525*v + 1013904223) & 0xffffffff
            if pattern != 2 or i%64 == 0:
                high = v & 0x80000000
            xs.append(high | (v & 0x7fffffff))
    ys = [x for x in xs if x < t]
    z = len(ys)*131 + (sum(ys) & 0xffffffff) + 1
    for x in ys:
        z = (z*131 + x + 1) & MASK
    if k%2:
        for x in xs:
            z = (z*131 + x + 1) & MASK
    return z


def fifo(k, seed, small):
    if small:
        c, seed = divmod(seed, 256)
    else:
        c = CAPS[k][seed%len(CAPS[k])]
    q = []
    z = 0
    for j in range(8 if small else 1024):
        v = j*137 + seed*17
        push = (seed >> j) & 1 if small else (
            j < 150 or v%7 < 4, j%2 == 0, (j+seed)%41 < 14, j%257 < 128)[k]
        accepted = len(q)<c if push else bool(q)
        removed = 0
        if accepted:
            if push:
                q.append(v%43)
            else:
                removed = q.pop(0)+1
        z = ((z*131 + accepted + 1)*131 + removed + 1) & MASK
    z = (z*131 + 992) & MASK
    for x in q:
        z = (z*131 + x + 1) & MASK
    return z


def expected(task, seed, small=False):
    if task == 'compact':
        sizes = [72,72] if small else [4]*8 + [384,384]
        model = compact
    else:
        sizes = [9*256] if small else [32]*4
        model = fifo
    sums = []
    for k, n in enumerate(sizes):
        z = 0
        for i in range(n):
            z = (z*1009 + model(k, seed+i, small)) & MASK
        sums.append(z)
    return sums
