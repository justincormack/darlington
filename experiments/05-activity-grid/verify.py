"""Check the stored batches against a layout-independent integer model."""
from functools import cache
from run import DATA, STAGES, csv

MAX = (1<<64)-1


@cache
def reference(w,s,mode,q,left,audit):
    cells = [MAX-i%127 if i%127 < 2 else
             (i*6364136223846793005+1442695040888963407)&MAX for i in range(8*w)]
    h = 0
    archive = []
    for t in range(6):
        if audit and t in (0,2):
            archive.append(cells.copy())
        old = cells[(t+1)*w-1]
        # Independently count each active sensor once. Rejection on the last
        # mixed interval must leave the state unchanged.
        accepted = not (mode=='mixed' and t==5)
        if accepted and not (mode=='mixed' and t==4):
            active = {r*w+j for r in range(8) for j in range(0,w,s)}
            if mode=='mixed' and t in (1,3):
                active.add(2)
            for i in active:
                cells[i] = min(cells[i]+1,MAX)
        h = (31*h+old+accepted)&MAX
        for i in range(0,len(cells),w):
            h = (31*h+sum(cells[i:i+w]))&MAX
        for j in range(q):
            start = (t+j)%3
            total = sum(sum(cells[r*w+left:r*w+left+w-1]) for r in range(start,start+6))
            h = (31*h+total)&MAX
    for grid in archive:
        for i in range(0,len(grid),w):
            h = (31*h+sum(grid[i:i+w]))&MAX
    return h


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
