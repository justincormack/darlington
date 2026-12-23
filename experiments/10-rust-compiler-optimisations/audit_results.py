"""Check stored experiments without compiling or timing anything."""
import sys
import tempfile
from pathlib import Path
from matrix import WORK, DATA, bench, sha
from measure import analyse, groups, jobs
from review import check, compare, read
from layout import layout, placements
from signs import signals
from breakdown import breakdown


def audit(linked):
    builds={}
    for f in sorted(DATA.glob('*-build.csv')):
        for row in read(f.stem):
            label=row['label']
            if label in builds:
                assert row==builds[label]
            builds[label]=row
            if linked:
                d=WORK/label
                assert sha(d/'grid')==row['binary']
                for key,ext in [('mir','mir'),('llvm','ll')]:
                    if key in row:
                        assert sha(d/('grid.'+ext))==row[key]
    for path in DATA.glob('*-tests.csv'):
        for r in read(path.stem):
            assert (int(r['tests']),int(r['traces']),int(r['batches']))==(5,136,7505)
    for path in DATA.glob('*-events.csv'):
        for r in read(path.stem):
            assert int(r['differences'])==(916 if r['variant']=='swap' else 0)
            assert int(r['rejected'])==5897
    check()
    groups['pilot-edit']=groups['edit']
    jobs['pilot-edit']=jobs['edit']
    with tempfile.TemporaryDirectory() as tmp:
        bench.run.DATA=Path(tmp)
        if linked:
            from emission import crosscheck
            crosscheck()
            for path in DATA.glob('*-signals.csv'):
                signals(path.stem.removesuffix('-signals'))
        for stage in list(groups):
            analyse(stage)
        for stage in placements:
            layout(stage,False)
        for stage in ['pilot-edit','edit','repeat','fresh']:
            compare(stage)
        breakdown()
        batches=0
        for stage in groups:
            rows=read(stage)
            assert len(rows)==14*len(jobs[stage])*sum(map(len,groups[stage].values()))
            assert all(r['label'] in builds for r in rows)
            batches+=len(rows)
        for path in Path(tmp).glob('*.csv'):
            assert path.read_bytes()==(DATA/path.name).read_bytes(),path.name
    for row in read('isolated'):
        n=int(row['n'])
        ref=(-n-n*(n+1)//2)*int(row['reps']) & bench.verify.MAX
        assert int(row['digest'])==ref
    print(len(builds),'builds,',batches,'service batches,',len(read('isolated')),'isolated batches')


if __name__=='__main__':
    audit('--linked' in sys.argv)
