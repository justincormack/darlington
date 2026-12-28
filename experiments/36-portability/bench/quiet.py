"""Repeat identical blocks, retry a sample if sibling counter moved."""
from reserve import *
group=sys.argv[1]
os.sched_setaffinity(0,{6})
with (out/(group+'.csv')).open() as inp, (out/(group+'Busy.csv')).open('w') as log:
    reader=csv.DictReader(inp)
    keep=csv.DictWriter(sys.stdout,reader.fieldnames,lineterminator='\n')
    busy=csv.DictWriter(log,reader.fieldnames,lineterminator='\n')
    keep.writeheader()
    busy.writeheader()
    for row in reader:
        label='ref' if row['tag']=='dup' else row['tag']
        exe=Path('build')/group/label/X/('bench'+row['pad'])
        assert sha(exe)==row['hash']
        for _ in range(25):
            start=sibling()
            values=dict(line.split() for line in execute(exe,X,int(row['seed']),190).splitlines())
            row.update(values,sibling_ticks=sibling()-start)
            if row['sibling_ticks']==0:
                keep.writerow(row)
                break
            busy.writerow(row)
        else: raise RuntimeError('no quiet sample')
