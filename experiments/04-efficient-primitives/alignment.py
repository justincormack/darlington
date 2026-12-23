"""Compare legal reads of the same four rows, including allocation and padding."""
from measure import (HERE, P, DATA, BIN, LEAN, record, save, emit, native, cost,
                     disassemble, output, median, defaultdict, csv, sys)
sys.path.insert(0,str(HERE.parent/'02-property-driven-updates'))
from analyse import interval


def run():
    record('Slices','check',[LEAN,'Slices.lean'])
    emit('Codec')
    emit('Alignment')
    rows = []
    for target in ['O1','O3']:
        exe = native('rows',[P/'Codec.c',P/'Alignment.c',HERE/'rows.c',HERE/'reduce.c'],target)
        ir = P/(target+'.ll')
        output(BIN/'leanc','-'+target,'-DNDEBUG','-S','-emit-llvm',HERE/'reduce.c','-o',ir)
        for fn in ['aligned','general','checked']:
            asm = disassemble(exe,fn)
            if fn=='checked':
                assert '<unknown>' in asm and '<known>' in asm
            else:
                assert 'call' not in asm
        for line in output(exe).splitlines():
            obs = line.split(',')
            if obs[3]=='known':
                assert obs[2]=='pad' and obs[7]=='4'
            rows.append([target,*obs])
    save('alignment','target round words layout path uses padding mod hits batches build loop total checksum',rows)
    save('alignment-build','module target wall_ns cpu_ns rss_kib',cost)


def analyse():
    obs = defaultdict(list)
    with (DATA/'alignment.csv').open() as f:
        for d in csv.DictReader(f):
            k = tuple(d[a] for a in 'target words layout path uses'.split())
            for scope in ['build','loop','total']:
                x = obs[k+(scope,)]
                assert len(x)==int(d['round'])
                x.append(int(d[scope])/int(d['batches']))
    rows = []
    for (t,n,l,p,u,s),v in sorted(obs.items()):
        assert len(v)==14
        ref = obs[t,n,l,'general',u,s]
        direct = obs[t,n,'lean','general',u,s]
        rows.append([t,n,l,p,u,s,median(v[5:]),*interval(v[5:],ref[5:]),*interval(v[5:],direct[5:])])
    save('alignment-summary','target words layout path uses scope ns vs_general lo hi effect vs_direct low high impact',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
    analyse()
