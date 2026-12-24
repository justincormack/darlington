"""Independent example after upstream changed ownership of --max-count at step 21."""
from builds import *
def probe():
    rows=[]
    for i in range(51):
        for a in 'ABC':
            exe=binary(i,a)
            assert sha(exe)==load(buildfile(i,a,'release'))['sha']
            got=run(exe,'--no-config','-U','-n','-m1','-A1',r'alpha\nbeta',
                    input=b'alpha\nbeta\nplain\nalpha\nbeta\n')
            rows.append([i,a,got.decode()])
            if a=='A':base=got
            assert got==base
    dump(D/'semantics.json',rows)
    summary=[row for n,row in enumerate(rows) if row[1]=='A' and (n==0 or rows[n-1][2]!=row[2])]
    print(summary)
if __name__=='__main__':probe()
