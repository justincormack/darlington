"""Per-request profiles for the training partition only."""
from app12 import *
from collections import Counter
import shlex


def sample(group,arms):
    os.sched_setaffinity(0,{CPU})
    summaries=[]
    hot=[]
    calls=[]
    for a in arms:
        exe=binary(a)
        for i in range(4):
            call(exe,group,i)
            cmd=args(exe,group,i)
            prefix=WORK/f'{a}-{group}-{i}'
            perf=prefix.with_suffix('.perf')
            loop='for j in {1..20}; do '+shlex.join(cmd)+' >/dev/null; test $? = '+str(int(i==1))+' || exit 2; done'
            elapsed=time.monotonic()
            run(['perf','record','-q','--no-buildid-cache','-e','cycles:u','-c','100003',
                 '-o',perf,'--','bash','-c',loop],WORK/group)
            elapsed=round(time.monotonic()-elapsed,3)
            lines=run(['perf','script','-i',perf,'-F','comm,ip,sym,dso']).splitlines()
            counts=Counter(s.strip().split(None,2)[2].split(' (')[0] for s in lines if s.strip().startswith('rg '))
            total=counts.total()
            assert total>0
            for name,count in counts.most_common(20):
                hot.append([a,i,clean(name)[:180],count,round(100*count/total,2)])
            stat=prefix.with_suffix('.stat')
            p=sp.run(['perf','stat','-x,','-o',stat,'-e','cycles:k,cycles:u,instructions:u,branches:u,branch-misses:u',
                      '--',*cmd],cwd=WORK/group,env=ENV,stdout=sp.DEVNULL)
            assert p.returncode==int(i==1)
            counters=[int(s.split(',')[0]) for s in stat.read_text().splitlines() if ':u,' in s or ':k,' in s]
            assert len(counters)==5,counters
            summaries.append([a,i,total,elapsed,*counters])
            if a=='A':
                trace=prefix.with_suffix('.trace')
                p=sp.run(['strace','-c','-o',trace,*cmd],cwd=WORK/group,env=ENV,stdout=sp.DEVNULL)
                assert p.returncode==int(i==1)
                for s in trace.read_text().splitlines():
                    items=s.split()
                    if len(items)>=5 and items[3].isdigit():
                        calls.append([a,i,items[-1],items[3],items[4] if len(items)>5 else 0])
    save(group+'-hot','arm query symbol samples pct',hot)
    save(group+'-stat','arm query samples record_seconds kernel_cycles user_cycles user_insns branches misses',summaries)
    if calls:
        save(group+'-syscalls','arm query call count errors',calls)


if __name__=='__main__':
    sample(sys.argv[1],sys.argv[2:])
