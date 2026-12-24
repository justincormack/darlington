"""Build and replay only new services. Reuse already checked controls for timing."""
from tools11 import save,read,sha,WORK
from service import build
from replay11 import replay
from measure11 import SOURCES,CASES,sample,analyse,DEV
import sys

NEW={'storage':['A-bytegrid','B3-packed','B3-bytegrid','C3-flat']}
SOURCES['storage']=[s+'-pair' for s in ['A-packed','B-packed']+NEW['storage']]
CASES['storage']=DEV
NEW['views']=['A-view','B3-view','C3-local']
SOURCES['views']=[a+'-packed-'+k for a in ('A','B3') for k in ('pair','material')]
SOURCES['views']+=[s+'-pair' for s in NEW['views']]
CASES['views']=[('early',w,s,m,0,0,split) for w,s,m in
                [(769,19,'distinct'),(2305,4,'mixed')] for split in ('even','early','late')]


NEW['owners']=[a+'-'+t for a in ('A','B3') for t in ('copy','reuse','consume')]+['C3-consume']
SOURCES['owners']=[s+'-pair' for s in ['A-packed','B3-packed']+NEW['owners']]
CASES['owners']=[(c,2305,4,m,0,0,'even') for c in ('early','required','audit')
                 for m in ('scan','mixed')]


NEW['edits']=[a+'-'+t for a in ('A','B3','C3') for t in ('edit','retain')]
SOURCES['edits']=[s+'-pair' for s in ['A-packed','B3-packed']+NEW['edits']]
CASES['edits']=DEV


def stage(name):
    if '--analyse' not in sys.argv:
        pairs=[s.split('-') for s in NEW[name]]
        rows=[build(a,s,m) for a,s in pairs for m in ['normal','events']]
        save(name+'-build','label source binary wall_ns inspect',rows)
        replay(pairs,name)
        if name=='owners':
            from snapshots import snapshots
            snapshots([('A','packed'),('B3','packed')]+pairs)
        sample(name)
    analyse(name)


if __name__=='__main__':
    stage(sys.argv[1])
