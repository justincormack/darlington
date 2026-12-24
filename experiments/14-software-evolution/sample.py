from common import *
for i in [1,3,4]:
    f=W/f'sample{i}'
    for j in range(6):
        query(W/'o','train',i,extra=['perf','record','-q','-o',str(f)+str(j),'-e','cycles','-c','100000'])
    import collections
    c=collections.Counter()
    for j in range(6):
        for line in run('perf','script','-i',str(f)+str(j),'-F','sym').decode().splitlines():
            c[line.strip()]+=1
    trace=Path(str(f)+'.trace')
    query(W/'o','train',i,extra=['strace','-c','-o',trace])
    dump(D/f'sample{i}.json',dict(total=c.total(),symbols=c.most_common(40),trace=trace.read_text().splitlines()))
