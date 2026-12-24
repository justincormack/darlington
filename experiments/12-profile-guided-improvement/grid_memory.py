"""Probe the same executables in separate processes, outside the timing rounds."""
from grid_score import *


def measure():
    os.sched_setaffinity(0,{CPU})
    rows=[]
    for label in ARMS:
        exe=folder(label)/'grid'
        rec=load('grid-'+label)
        assert sha(exe)==rec['binary']
        for k in cases(FRESH):
            n=12 if k[1]<1500 else 4
            wire,digest=payload(k)
            out=WORK/'grid-rss'
            p=sp.run(['/usr/bin/time','-f','%M','-o',out,*argv(exe,k,n)],
                     input=wire,capture_output=True,check=True)
            assert int(p.stdout.split()[-1])==digest*n%(1<<64)
            rows.append([label,*k,n,int(out.read_text()),rec['size_text'],rec['file_bytes']])
    save('grid-memory','arm '+KEY+' reps rss_kib size_text file_bytes',rows)


if __name__=='__main__':
    measure()
