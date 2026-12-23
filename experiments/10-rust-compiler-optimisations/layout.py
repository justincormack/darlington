"""09 linker note control. Compare the same source at four placements."""
from matrix import build, WORK, bench, sys, re, sha
from measure import groups, jobs, sample, analyse
from signs import functions,part

placements={'sum':('3',['base','scalar','lanes','pairs'],['rect'])}
placements['split']=('3',['base','split'],['apply','once','validate'])
placements['equal']=('3',['split','equal'],['apply'])
placements['scan']=('3',['base','dense'],['scan'])
placements['size']=('3',['base','share'],['rect','words'])
placements['bounds']=('3',['equal','checked','assume'],['apply','helper'])
placements['release']=('release',['base','split'],['apply','once'])
jobs['release']=jobs['split']
jobs['ordinary']=jobs['fresh']
placements['fresh']=('3',['base','joined'],['rect','scan','apply','once','validate'])
placements['ordinary']=('release',['base','joined'],['rect','scan','apply','once'])


def snapshot(label,parts):
    def norm(line):
        body=line.split(':',1)[1].strip().split('#')[0].strip()
        body=re.sub(r'-?0x[0-9a-f]+\(%rip\)','off(%rip)',body)
        return re.sub(r'[0-9a-f]+ <','addr <',body)
    for name,a in functions(WORK/label).items():
        if part(name) in parts:
            start=int(a.split(':')[0],16)
            yield name,start,[norm(l) for l in a.splitlines()]


def layout(stage,generate,mode=None):
    p,vs,parts=placements[stage]
    tag=stage+'-layout'
    jobs[tag]=jobs[stage]
    groups[tag]={p+'-'+str(n):vs for n in [4,20,36,52]}
    if generate and mode!="--sample":
        builds,spots=[],[]
        for v in vs:
            ref={k:ops for k,_,ops in snapshot(v+'-'+p,parts)}
            assert ref
            for n in [4,20,36,52]:
                row,_=build(v,p,n)
                builds.append(row)
                code=list(snapshot(row[0],parts))
                assert set(k for k,_,_ in code)==ref.keys()
                for k,start,ops in code:
                    spots.append([row[0],part(k),hex(start),start%64,int(ops==ref[k])])
        bench.run.save(tag+'-build','label source binary text',builds)
        bench.run.save(tag+'-sites','label part address mod64 same_ops',spots)
        if mode=="--prepare":
            return
    if generate:
        sample(tag)
    analyse(tag)


if __name__=='__main__':
    layout(sys.argv[1],'--analyse' not in sys.argv,sys.argv[2] if len(sys.argv)>2 else None)
