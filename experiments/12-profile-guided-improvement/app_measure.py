from app12 import *
from score12 import score,FACTOR,defaultdict


def freeze(group,arms):
    record(group+'-freeze',{a:dict(exe=sha(binary(a)),record=sha(DATA/('app-'+a+'.json'))) for a in arms})


def measure(tag,group,arms):
    truth(group)
    for a in arms:
        meta=load('app-'+a)
        assert sha(binary(a))==meta['metrics']['binary']
        check(binary(a),group)
    rng=random.Random(1212)
    jobs=list(range(4))
    rows=[]
    before=start()
    for r in range(14):
        rng.shuffle(jobs)
        for i in jobs:
            rng.shuffle(arms)
            for a in arms:
                cmd=args(binary(a),group,i)
                t=time.perf_counter_ns()
                with sp.Popen(cmd,cwd=WORK/group,env=ENV,stdout=sp.DEVNULL,stderr=sp.DEVNULL) as p:
                    _,status,usage=os.wait4(p.pid,0)
                    elapsed=time.perf_counter_ns()-t
                    p.returncode=os.waitstatus_to_exitcode(status)
                    assert p.returncode==int(i==1)
                rows.append([a,group,i,r,elapsed,int(usage.ru_utime*1e6),int(usage.ru_stime*1e6),
                             usage.ru_maxrss,usage.ru_majflt,p.returncode])
    finish(tag,before)
    save(tag,'arm group query round ns user_us sys_us rss_kib faults exit',rows)


def analyse(tag,pairs):
    times=defaultdict(list)
    cls={}
    for r in read(tag):
        i=int(r['query'])
        t=times[r['arm'],i]
        assert len(t)==int(r['round']) and int(r['exit'])==int(i==1)
        t.append(int(r['ns']))
        cls[i]=category(i)
    assert len(cls)==4
    score(tag,times,cls,WEIGHTS,pairs)


def stage(tag,group,arms,pairs):
    if '--analyse' not in sys.argv:
        if group in ('first','shift','revision') and tag=='rg-'+group:
            assert load(group+'-freeze')=={a:dict(exe=sha(binary(a)),record=sha(DATA/('app-'+a+'.json'))) for a in arms}
        measure(tag,group,list(arms))
    analyse(tag,pairs)


if __name__=='__main__':
    if sys.argv[1]=='baseline':
        stage('baseline','train','AB',['BA'])
    if sys.argv[1]=='dev':
        stage('rg-dev','dev','ABHI',['BA','HA','IA','HB'])
