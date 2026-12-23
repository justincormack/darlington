"""Separate the common receipt volume from representation-specific payload."""
from compile_grid import bench
from rank import read
from study import packets


def summarize():
    costs = {(r['label'],r['width'],r['mode'],r['split']):r for r in read('b-alloc')}
    rows = []
    for r in read('split-cells'):
        name,w,mode,split = [r[k] for k in ['label','width','mode','split']]
        chunks = [bytes.fromhex(line.decode()) for line in
                  packets(int(w),int(r['stride']),mode,split).splitlines()]
        first = sum(map(len,chunks[:6]))
        total = sum(map(len,chunks))
        a = costs[name,w,mode,split]
        # Live logical report payload beyond the receive slots, excluding spare capacity.
        retained = first if name=='borrowed-release' else 8*((total-12)//4)
        rows.append([name,w,mode,split,total,first,retained,a['requests'],a['bytes'],a['peak'],
                     r['setup'],r['update'],r['total'],r['ratio'],r['lo'],r['hi']])
    bench.run.save('delivery','label width mode split receipt first retained requests bytes peak setup update total ratio lo hi',rows)


if __name__=='__main__':
    summarize()
