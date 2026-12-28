"""Run after inject.py on both fresh source trees. Use a single CPU and warm restored files."""
import random, sys, csv, tempfile, shutil, hashlib, subprocess as sp, os
from pathlib import Path
root=Path.home()/'.cache/darl37'
rng=random.Random(371)
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('seed history rep order arm sha256 pages calls leaves digest ns'.split())
with tempfile.TemporaryDirectory(dir=root) as temp:
    db=Path(temp)/'replay'
    for history in [51,81]:
        src=Path(temp)/str(history)
        sp.run([sys.argv[1],'init',src,'41',str(history)],check=True)
        for rep in range(-1,9):
            values=[]
            for order,arm in enumerate(rng.sample([0,1],2)):
                db.unlink(missing_ok=True)
                shutil.copyfile(src,db)
                with db.open('rb') as f:
                    os.fsync(f.fileno())
                    f.read()
                b=sys.argv[2+arm]
                r=sp.run([b,'run',db,'41','point'],capture_output=True,text=True,check=True)
                row=r.stderr.strip().split(',')
                assert row[2]=='192000'
                values.append(row[:-1])
                w.writerow([41,history,rep,order,arm,hashlib.sha256(Path(b).read_bytes()).hexdigest(),*row])
            assert values[0]==values[1]
