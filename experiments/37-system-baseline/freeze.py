"""Collect immutable source diffs, logs and nominations from private development repos."""
import csv,sys,subprocess as sp
from pathlib import Path
root=Path(sys.argv[1])
out=Path('workers')
out.mkdir(exist_ok=True)
with (out/'manifest.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['worker','version','utc','private_commit','tagged_delivery','patch'])
    for worker in ('A1','B1','B2','A2'):
        d=root/worker
        def git(*args):
            return sp.check_output(['git','-C',d,*args],text=True).strip()
        (out/(worker+'.md')).write_text('\n'.join(line.rstrip() for line in (d/'LOG.md').read_text().splitlines())+'\n')
        winner=git('rev-parse','nominated')
        tags=['baseline']+sorted(git('tag','-l','cp*').split())
        assert winner in [git('rev-parse',t) for t in tags]
        for tag in tags:
            rev=git('rev-parse',tag)
            patch=''
            if tag!='baseline':
                patch=worker+tag+'.patch'
                content=sp.check_output(['git','-C',d,'diff','--binary','baseline',tag,'--','redb/src','redb/tests'])
                (out/patch).write_bytes(content)
            w.writerow([worker,tag,git('show','-s','--format=%cI',tag),rev,int(winner==rev),patch])
(out/'C.md').write_text((root/'C'/'ASSESS.md').read_text())
# Preserve per-run endpoints and identities, omitting redundant intermediate marks from exploration.
with (out/'development.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    first=True
    for worker in ('A1','B1','B2','A2'):
        for trial in sorted((root/worker).glob('*.csv')):
            with trial.open() as raw:
                reader=csv.DictReader(raw)
                if not reader.fieldnames or 'phase' not in reader.fieldnames:
                    continue
                if first:
                    w.writerow(['worker','trial']+reader.fieldnames)
                    first=False
                for row in reader:
                    if row['phase']=='done':
                        w.writerow([worker,trial.stem,*row.values()])
