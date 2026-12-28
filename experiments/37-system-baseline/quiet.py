"""Host interference gate. Decides by external activity alone, never benchmark values."""
import csv, os, subprocess, sys, time
from pathlib import Path

def observe():
    builds=subprocess.run(['pgrep','-x','rustc|cargo-nextest|ld.lld'],capture_output=True,text=True).stdout.split()
    fields=list(map(int,next(x for x in Path('/proc/stat').read_text().splitlines() if x.startswith('cpu13 ')).split()[1:9]))
    return len(builds),sum(fields)-fields[3]-fields[4],sum(fields)

def sample():
    n,x,y=observe()
    time.sleep(.5)
    m,a,b=observe()
    return max(n,m), (a-x)/max(1,b-y)

def block(output,cmd):
    if output.exists():
        assert len(output.read_text().splitlines())==805, 'incomplete block, review before resuming'
        return
    log=output.parent/'activity.csv'
    rejected=output.parent/'interference'
    start=1+len(list(rejected.glob(output.stem+'-*.csv')))
    with log.open('a') as f:
        writer=csv.writer(f,lineterminator='\n')
        if f.tell()==0:writer.writerow(['id','attempt','stage','utc_epoch','compilers','sibling_busy'])
        for attempt in range(start,start+10):
            good=0
            while good<2:
                n,busy=sample()
                writer.writerow([output.stem,attempt,'gate',time.time(),n,round(busy,4)])
                good=good+1 if n==0 and busy<.25 else 0
                f.flush()
                if n:time.sleep(2)
            contaminated=False
            with output.open('w') as raw:
                p=subprocess.Popen(cmd,stdout=raw)
                while p.poll() is None:
                    n,busy=sample()
                    writer.writerow([output.stem,attempt,'run',time.time(),n,round(busy,4)])
                    if n or busy>=.25:
                        contaminated=True
            assert p.returncode==0,(output,p.returncode)
            f.flush()
            if not contaminated:return
            folder=output.parent/'interference'
            folder.mkdir(exist_ok=True)
            output.rename(folder/(output.stem+f'-{attempt}.csv'))
            timing=Path(cmd[2])
            timing.rename(folder/(timing.stem+f'-{attempt}.time'))
        raise SystemExit('Persistent host interference. Stop to review.')

if __name__=='__main__':
    block(Path(sys.argv[1]),sys.argv[2:])
