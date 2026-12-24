"""After a timeout, wait for a quiet host before resuming the unchanged schedule."""
from campaign import *

def pressure(resource):
    return float(Path('/proc/pressure',resource).read_text().split()[1].split('=')[1])

def idle():
    return list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))

def quiet():
    ok=0
    while ok<6:
        before=idle()
        time.sleep(2)
        ticks=np.subtract(idle(),before)
        share=ticks[3]/ticks.sum()
        cpu=pressure('cpu')
        mem=pressure('memory')
        print(time.strftime('%H:%M:%S',time.gmtime()),round(share,3),cpu,mem,flush=True)
        ok=ok+1 if share>.93 and cpu<1 and mem<.5 and sp.run(["pgrep","-x","cargo-nextest"],stdout=sp.DEVNULL).returncode==1 else 0

if __name__=='__main__':
    for group in sys.argv[1:]:
        m=manifest(group)
        assert load('freeze-'+group)==m
        for args in m['jobs']:
            tag,a,_,_,seed,mode,*_=args
            if not (D/tag/f'{seed}-{mode}-{a}.json.gz').exists():quiet()
            collect(*args)
