"""Separate phase samples, restricted to the server worker."""
from run13 import *
import collections, signal

def sample(a,mode):
    tag='sample-'+a+'-'+mode
    out=W/(tag+'.perf')
    with server(a) as pid:
        tid=next(f.parent.name for f in Path('/proc',str(pid),'task').glob('*/comm') if '_work_0' in f.read_text())
        p=sp.Popen(['perf','record','--no-buildid-cache','-q','-o',out,'-e','cycles','-c','200003','-t',tid])
        try:
            time.sleep(.12)
            r=replay(pid,128000,3,107,mode,4)
        finally:
            p.send_signal(signal.SIGINT)
            p.wait(timeout=10)
    lines=cmd('perf','script','-i',out,'-F','ip,sym,dso').splitlines()
    counts=collections.Counter(s.strip().split(None,1)[1].split(' (')[0] for s in lines if s.strip())
    assert counts.total()>2000
    save(tag,dict(samples=counts.total(),kernel=sum('kernel.kallsyms' in s for s in lines),
                  top=counts.most_common(32),sha=sha(out),run=r))

if __name__=='__main__':
    for a in sys.argv[1:]:
        for m in ['ordinary','large']:sample(a,m)
