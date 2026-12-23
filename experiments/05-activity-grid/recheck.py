"""Hold layout constant and vary only the reduction path on aligned views."""
from run import P, BIN, CLANG, Path, output, shlex, save, median, ratio, defaultdict, random, sys


def counters():
    return {line.split()[0]:list(map(int,line.split()[1:9]))
            for line in Path('/proc/stat').read_text().splitlines() if line.startswith('cpu')}


def recheck(tag,align=0):
    b = P/'.lake/build/bin'
    src = (P/'words.c').read_text()
    assert src.count('return aligned(p,len);')==1
    if align:
        src = '''
extern char *getenv(const char *);
static int plain;
__attribute__((constructor)) static void init_plain(void) {
    char *value = getenv("USE_GENERAL");
    plain = value && value[0]=='1';
}
''' + src.replace('return aligned(p,len);','return plain ? general(p,len) : aligned(p,len);')
    else:
        src = src.replace('return aligned(p,len);','return general(p,len);')
    (P/'plain.c').write_text(src)
    output(BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto','-c','plain.c',cwd=P)
    args = shlex.split((b/'service.rsp').read_text())
    args[args.index('words.o')] = 'plain.o'
    if align:
        output(BIN/'leanc','-O3','-DNDEBUG','-DLEAN_EXPORTING','-fno-lto','-c','reduce.c',
               f'-falign-functions={align}','-o','placed.o',cwd=P)
        args[args.index('reduce.o')] = 'placed.o'
    dest = P/tag
    output(CLANG,'-o',dest,*args,cwd=P)
    executables = {'plain':[dest],'normal':[b/'service']}
    if align:
        executables = {k:['env',f'USE_GENERAL={int(k=="plain")}',dest] for k in executables}
    checks,rows,summary = {},[],[]
    runs = defaultdict(list)
    rng = random.Random(242)
    before = counters()
    for r in range(14):
        jobs = [(w,x,k) for w in [512,4095] for x in [0,1] for k in executables]
        rng.shuffle(jobs)
        for w,x,k in jobs:
            v = list(map(int,output(*executables[k],'pad','current','early',str(w),
                                    '16','scan','8',str(x),'16').split()))
            assert checks.setdefault((w,x),v[-1])==v[-1]
            rows.append([r,w,x,k,v[0],v[4],v[-1]])
            runs[w,x,k,'total'].append(v[0]/16)
            runs[w,x,k,'query'].append(v[4]/16)
    after = counters()
    cpu = []
    for core,counts in before.items():
        delta = [a-b for a,b in zip(after[core],counts)]
        cpu.append([core,sum(delta),delta[3],1-delta[3]/sum(delta)])
    for (w,x,k,scope),v in sorted(runs.items()):
        if k=='normal':
            a,b = v[5:],runs[w,x,'plain',scope][5:]
            summary.append([w,x,scope,median(a),median(b),*ratio(a,b)])
    save(tag+'-cpu','core ticks idle busy',cpu)
    save(tag,'round width left variant total query digest',rows)
    save(tag+'-effects','width left scope normal_ns plain_ns ratio lo hi',summary)


if __name__=='__main__':
    recheck('control')
    for n in [32,64]:
        recheck('placed'+str(n),n)
