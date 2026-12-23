"""Check the stored batches against a layout-independent integer model."""
from functools import cache
from run import DATA, STAGES, csv

MAX = (1<<64)-1


def decode(w, wire):
    if len(wire) == 6:
        if any(len(m) != 1 for m in wire):
            raise ValueError('scheduled frame length')
        return [[r*w+j for r in range(8) for j in range(0,w,m[0])]
                if m[0] else [] for m in wire]
    if len(wire) != 12:
        raise ValueError('frame count')
    ids = [[] for _ in range(6)]
    counts = [0]*6
    for m in wire:
        if not m or len(m)%4 != 1 or m[0]>=6:
            raise ValueError('fragment')
        counts[m[0]] += 1
        ids[m[0]].extend(int.from_bytes(m[i:i+4],'little') for i in range(1,len(m),4))
    if counts != [2]*6:
        raise ValueError('fragment counts')
    return ids


def trace(w,wire,q,left,audit):
    """Return exact per-interval observations from the packet bytes."""
    cells = [MAX-i%127 if i%127 < 2 else
             (i*6364136223846793005+1442695040888963407)&MAX for i in range(8*w)]
    h = 0
    archive, steps = [], []
    for t,ids in enumerate(decode(w,wire)):
        if audit and t in (0,2):
            archive.append(cells.copy())
        old = cells[(t+1)*w-1]
        active = set(ids)
        accepted = all(i < len(cells) for i in active)
        if accepted:
            for i in active:
                cells[i] = min(cells[i]+1,MAX)
        totals = [sum(cells[i:i+w])&MAX for i in range(0,len(cells),w)]
        rects = []
        for j in range(q):
            start = (t+j)%3
            total = sum(sum(cells[r*w+left:r*w+left+w-1]) for r in range(start,start+6))
            rects.append(total&MAX)
        steps.append([accepted,old,cells.copy(),totals,rects])
        h = (31*h+old+accepted)&MAX
        for value in totals+rects:
            h = (31*h+value)&MAX
    for grid in archive:
        for i in range(0,len(grid),w):
            h = (31*h+sum(grid[i:i+w]))&MAX
    return [steps,archive,h]


def packets(w,s,mode):
    if mode=='scan':
        return [bytes([s])]*6
    base = [r*w+j for r in range(8) for j in range(0,w,s)] if s else []
    ids = [base]*6
    if mode=='mixed':
        ids[1] = ids[3] = [2,*base,2]
        ids[4] = []
        ids[5] = [2,*base,2,8*w]
    def part(t,x):
        return bytes([t])+b''.join(i.to_bytes(4,'little') for i in x)
    return ([part(t,x[:len(x)//2]) for t,x in enumerate(ids)] +
            [part(t,x[len(x)//2:]) for t,x in reversed(list(enumerate(ids)))])


@cache
def reference(w,s,mode,q,left,audit):
    return trace(w,packets(w,s,mode),q,left,audit)[2]


def verify(stage):
    keys = set()
    with (DATA/(stage+'.csv')).open() as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames[:reader.fieldnames.index('reps')]
        for row in reader:
            key = tuple(row[k] for k in fields)
            assert key not in keys, key
            keys.add(key)
            mode = row.get('mode','scan')
            expected = reference(int(row['width']),int(row['stride']),mode,
                                 int(row.get('queries',0)),int(row.get('left',0)),
                                 row['caller']=='audit')
            assert int(row['checksum'])==(int(row['reps'])*expected)&MAX, (stage,key)
    assert all({int(k[-1]) for k in keys if k[:-1]==cell}==set(range(14))
               for cell in {k[:-1] for k in keys})
    print(stage,len(keys),'batches passed')


if __name__=='__main__':
    for stage in [*STAGES,'loaded/queries']:
        verify(stage)
