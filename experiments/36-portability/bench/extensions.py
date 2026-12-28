from reserve import *
def extra(group):
    yield X,'ref',[Path('pilot/step.rs')],Path('pilot/x86-r.json')
    if group=='fresh':
        for isa,arch in [('x86',X),('arm',Y)]:
            yield arch,'fresh',[Path('fresh/'+isa+'.S')],Path('fresh/'+isa+'.json')
        return
    assert group=='transfer'
    yield X,'Mbase',[Path('transfer/M/base.S')],Path('transfer/M/base.json')
    yield X,'Mtarget',[Path('workers/D/base/x86.S')],Path('workers/D/base/x86.json')
    yield X,'Rtarget',[Path('transfer/R/origin.rs')],Path('workers/A/base/second.json')
    for arm,name in [('M','x86.S'),('R','step.rs')]:
        for j in range(5):
            t=Path('transfer')/arm/str(j)
            if (t/name).exists():
                yield X,arm+str(j),[t/name],t/'x86.json'
if __name__=='__main__':
    runcheck(sys.argv[1],extra(sys.argv[1]))
