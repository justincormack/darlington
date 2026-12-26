"""Reuse 31's paired timing protocol and 27's guarded scan workload."""
from lower import D, public, ROOT, session, sys, resource
sys.path.insert(0,str(public))
import native
W=session.WORK
KEYS={'pair':['base','R1','R3','P1','P1v','P2','P3','P3v','P4','P5','P5v'],
      'scan':['vector','Q1','Q1v','Q2']}
def setup(task,seed):
    here=W/task
    here.mkdir(exist_ok=True)
    native.WORK=W
    native.HERE=here
    native.SEED=seed
    probe=(public/'probe.S').read_text()
    if task=='pair':
        src=(public/'native.c').read_text().replace('310001',str(seed)).replace('310031',str(seed))
    else:
        native.CLASSES=('random','short','aligned','repeated')
        parent=ROOT.parents[1]/'27-representation-optimisation'
        driver=(parent/'driver.c').read_text()
        driver=driver.replace('extern void work(', 'static void (*work)(')
        driver=driver.replace('int main(', 'int public_tests(')
        driver=driver[:driver.index('    int rounds=atoi')]+'    return 1;}\n'
        driver=driver.replace("static void trial(","static U last_ns;\nstatic void trial(").replace('if(mode)printf("%d %lu %lu %d\\n",k,first,elapsed,repeat);',"(void)first;last_ns=elapsed;")
        src='#define SEED '+str(seed)+'\n'+driver+'\n'+(ROOT/'scan.c').read_text()
        probe=(parent/'abi.s').read_text().replace('call work','call QWORD PTR [rip+target]')
    (here/'probe.S').write_text(probe)
    (here/'native.c').write_text(src)
def main():
    task=sys.argv[1]
    seed=320031 if task=='pair' else 320032
    setup(task,seed)
    keys=KEYS[task]
    dest=D/('native-'+task+'.json')
    # Allow partial pilots with fewer keys and no archival writes.
    if sys.argv[2:]==['repeat']:
        # Separate launch with reversed competitor load order, same inputs.
        keys=[keys[0],*reversed(keys[1:])]
        dest=D/('repeat-'+task+'.json')
    elif len(sys.argv)>2:
        keys=sys.argv[2:]
        dest=W/(task+'-pilot.json')
    for key in keys:
        m=session.read(D/(key+'.json'))
        for p,h in m['pads'].items():
            assert h==native.sha(W/key/(p+'.so'))
    text=(public/'native.py').read_text().replace('range(3), 3','range(len(CLASSES)), len(CLASSES)').replace("['pair','bitmap']","['pair','scan']")
    # Use the inherited wrapper with task-specific paths and class count.
    exec(text[text.index('def measure('):text.index('if __name__')],native.__dict__)
    sys.argv=['native.py',task,*keys,'--output',str(dest)]
    native.main()
    output=session.read(dest)
    output['source']={f:native.sha(native.HERE/f) for f in ('probe.S','native.c')}
    cost=resource.getrusage(resource.RUSAGE_CHILDREN)
    output['children_cpu_s']=cost.ru_utime+cost.ru_stime
    output['peak_child_kib']=cost.ru_maxrss
    session.write(dest,output)
if __name__=='__main__':main()
