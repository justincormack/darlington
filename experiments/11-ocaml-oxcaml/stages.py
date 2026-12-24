"""Build and replay only new services. Reuse already checked controls for timing."""
from tools11 import save,read,sha,WORK
from service import build
from replay11 import replay
from measure11 import SOURCES,CASES,sample,analyse,DEV
import sys

NEW={'storage':['A-bytegrid','B3-packed','B3-bytegrid','C3-flat']}
SOURCES['storage']=[s+'-pair' for s in ['A-packed','B-packed']+NEW['storage']]
CASES['storage']=DEV


def stage(name):
    if '--analyse' not in sys.argv:
        pairs=[s.split('-') for s in NEW[name]]
        rows=[build(a,s,m) for a,s in pairs for m in ['normal','events']]
        save(name+'-build','label source binary wall_ns inspect',rows)
        replay(pairs,name)
        sample(name)
    analyse(name)


if __name__=='__main__':
    stage(sys.argv[1])
