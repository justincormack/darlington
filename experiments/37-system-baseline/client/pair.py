"""Paired lifecycle runs. Example: python3 pair.py ./ref target/release/client37 41 51 5 > raw.csv"""
import csv, hashlib, os, random, shutil, subprocess, sys, tempfile, time
from pathlib import Path

classes = ['point', 'range', 'churn', 'control']
fields = 'phase wall cpu ops bytes digest rss peak writes reads size'.split()
root = Path.home()/'.cache'/'darl37'
root.mkdir(parents=True, exist_ok=True)

def call(binary, *args):
    return subprocess.check_output([binary, *map(str,args)],text=True,timeout=10)

def compare(base, other, seed, history, reps):
    rng=random.Random(seed+history)
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('seed history rep class arm order start_ns hash'.split()+fields)
    binaries=[base,other]
    hashes=[hashlib.sha256(Path(b).read_bytes()).hexdigest() for b in binaries]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        src,db=Path(tmp)/'initial',Path(tmp)/'live'
        call(base,'init',src,seed,history)
        def restore():
            db.unlink(missing_ok=True)
            shutil.copyfile(src,db)
            with db.open('rb') as f:
                os.fsync(f.fileno())
                f.read()
        for arm,b in enumerate(binaries):
            restore()
            call(b,'boundary',db,seed)
            restore()
            assert subprocess.run([b,'crash',db,str(seed)],timeout=10).returncode==73
            for reader in [base,b]:
                recovered=Path(tmp)/'recovery'
                shutil.copyfile(db,recovered)
                row=call(reader,'recover',recovered,seed).strip().split(',')
                writer.writerow([seed,history,-2,'recovery',arm,int(reader==b),time.time_ns(),hashes[arm]]+row)
        for rep in range(-1,reps):
            for name in rng.sample(classes,len(classes)):
                endpoints=[]
                for order,arm in enumerate(rng.sample([0,1],2)):
                    restore()
                    stamp=time.time_ns()
                    result=call(binaries[arm], 'check' if rep<0 else 'run',db,seed,name)
                    for row in csv.reader(result.splitlines()):
                        writer.writerow([seed,history,rep,name,arm,order,stamp,hashes[arm]]+row)
                    assert row[0]=='done'
                    endpoints.append(row[3:6])
                assert endpoints[0]==endpoints[1],endpoints
            sys.stdout.flush()

if __name__=='__main__':
    compare(*sys.argv[1:3],*map(int,sys.argv[3:]))
