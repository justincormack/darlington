"""Small hardware and optimisation diagnostics. Excluded from timing."""
from grid12 import *


def remarks():
    results={}
    for a in 'ABCD':
        config=load('grid-'+a)
        d=folder(a)
        flags=config['build']['flags'].replace('$W',str(WORK))
        log=cargo(WORK/('source-'+config['variant']),d/'remarks','activity-grid',
                  flags+' -Cremark=loop-vectorize -Cdebuginfo=1')
        lines=(d/'remarks.log').read_text().splitlines()
        log['messages']=[clean(l.strip()) for l in lines if 'loop-vectorize (' in l and
                         ('(success)' in l or 'src/idiomatic' in l or 'src/borrowed' in l)][:12]
        results[a]=log
    record('remarks',results)


def counters():
    os.sched_setaffinity(0,{CPU})
    rows=[]
    for a in ['A4','A20','A36','A52','B4','B20','B36','B52','Ar','Ab','Br','Bb']:
        k=('early',4095,1,'scan',8,0,'even')
        out=WORK/'stat'
        cmd=['/usr/bin/time','-f','%M','-o',WORK/'rss','perf','stat','-x,','-o',out,'-e',
             'cycles:u,instructions:u,branches:u,branch-misses:u','--',*argv(folder(a)/'grid',k,253)]
        for r in range(3):
            p=sp.run(cmd,input=payload(k)[0],capture_output=True,check=True)
            assert int(p.stdout.split()[-1])==payload(k)[1]*253%(1<<64)
            values=[l.split(',')[0] for l in out.read_text().splitlines() if ',Lu' in l or ',cycles' in l or ',instructions' in l or ',branch' in l]
            assert len(values)==4,values
            rows.append([a,r,*values])
    save('counters','arm round cycles instructions branches misses',rows)


if __name__=='__main__':
    remarks()
    counters()
