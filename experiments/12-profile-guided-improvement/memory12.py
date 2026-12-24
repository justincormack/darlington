"""Measure RSS with a small launcher to avoid inheriting Python's high water."""
from app12 import *


def measure(group,arms):
    rows=[]
    for a in arms:
        for i in range(4):
            out=WORK/'rss'
            p=sp.run(['/usr/bin/time','-f','%M','-o',out,*args(binary(a),group,i)],
                     cwd=WORK/group,env=ENV,stdout=sp.DEVNULL,stderr=sp.PIPE)
            assert p.returncode==int(i==1) and not p.stderr
            rows.append([a,i,int(out.read_text().splitlines()[-1])])
    save(group+'-memory','arm query rss_kib',rows)


if __name__=='__main__':
    measure(sys.argv[1],sys.argv[2:])
