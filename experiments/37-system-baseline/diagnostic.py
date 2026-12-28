"""Additional development-only paired instruction counts, unmodified scored executables."""
import sys,tempfile,shutil,subprocess,os,random,csv
from pathlib import Path
rng=random.Random(37)
root=Path(sys.argv[1])
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow(['class','rep','id','event','value'])
with tempfile.TemporaryDirectory(dir=Path.home()/'.cache/darl37') as d:
    init=Path(d)/'init'
    db=Path(d)/'live'
    def binary(name):
        folder='base' if name=='base' else 'test-'+name
        return root/folder/'target/release/client37'
    subprocess.run([binary('base'),'init',init,'41','51'],check=True)
    for c in ['point','range']:
        for rep in range(5):
            for name in rng.sample(sys.argv[2:],len(sys.argv)-2):
                db.unlink(missing_ok=True)
                shutil.copyfile(init,db)
                with db.open('rb') as f:
                    os.fsync(f.fileno())
                    f.read()
                result=subprocess.run(['perf','stat','-x,','-e','cycles:u,instructions:u,branches:u,branch-misses:u',
                                       binary(name),'run',db,'41',c],capture_output=True,text=True,check=True)
                for line in result.stderr.splitlines():
                    fields=line.split(',')
                    if len(fields)>3 and fields[0].isdigit():
                        w.writerow([c,rep,name,fields[2],fields[0]])
