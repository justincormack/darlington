"""Track the shared reduction and its callers even across inlining changes."""
from matrix import output, WORK, DATA, bench, args
import subprocess

rows=[]
for p in ['3','s','release']:
    for v in ['base','share']:
        label=v+'-'+p
        exe=WORK/label/'grid'
        sizes=[0]*4
        for line in output('nm','-CS',exe).splitlines():
            fields=line.split(' ',3)
            if len(fields)!=4:
                continue
            _,size,_,name=fields
            if name=='activity_grid::rectangles':
                i=0
            elif name=='activity_grid::reduction::sum_words':
                i=1
            elif 'Copied<core::slice::iter::Iter<u64>>' in name and 'fold::<u64, <u64>::wrapping_add>' in name:
                i=2
            elif 'activity_grid::reduction::sum_words' in name:
                i=3
            else:
                continue
            sizes[i]+=int(size,16)
        rows.append([label,*sizes,sum(sizes)])
bench.run.save('size-functions','label rect words fold row_helpers sum',rows)

d=WORK/'dense-3'
cmd=args('3')
cmd[1]='rustc'
log=subprocess.run(cmd+['--lib','--','-Cremark=loop-vectorize','-Cdebuginfo=1'],
                   cwd=d,text=True,capture_output=True,check=True).stderr
lines=[s.replace(str(d),'<crate>') for s in log.splitlines()
       if 'loop-vectorize (' in s and ('idiomatic.rs:' in s or 'cost-model' in s)]
(DATA/'dense-remarks.txt').write_text('\n'.join(lines)+'\n')
