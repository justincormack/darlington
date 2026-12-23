"""Review signals for the pinned version. Missing and split functions need inspection."""
from matrix import WORK, DATA, bench, output, re, sha
import csv
import sys


def part(name):
    if 'StepBy<core::slice::iter::IterMut<u64>>' in name and 'spec_fold' in name:
        return 'step_fold'
    if 'activity_grid::borrowed::checked::Interval' in name:
        return 'helper'
    if name=='activity_grid::rectangles':
        return 'rect'
    if name.endswith('Borrowed as activity_grid::Grid>::apply'):
        return 'apply'
    if name=='activity_grid::idiomatic::scan':
        return 'scan'
    if name.startswith('activity_grid::idiomatic::once::') and 'positions' in name:
        return 'once'
    if 'try_fold' in name and 'positions' in name:
        return 'validate'
    if name.startswith('activity_grid::borrowed::') and 'positions' not in name:
        return 'helper'
    if name=='activity_grid::reduction::sum_words':
        return 'words'


def functions(d,file='asm'):
    asm = (d/file).read_text()
    return {k:v for k,v in re.findall(r'^[0-9a-f]+ <(.+)>:\n([\s\S]*?)\n\n',asm,re.M) if part(k)}


def inspect(row):
    label=row['label']
    d=WORK/label
    assert sha(d/'grid')==row['binary']
    asm=functions(d)
    ir=dict(re.findall(r'^; (.+)\n(?:; Function Attrs: .*\n)?(define .*?\n[\s\S]*?^})',
                       (d/'grid.ll').read_text(),re.M))
    assert 'fn sum_words(' in (d/'grid.mir').read_text()
    for line in output('nm','-CS',d/'grid').splitlines():
        fields=line.split(' ',3)
        if len(fields)!=4 or not (key:=part(fields[3])):
            continue
        start,size,_,name=fields
        a=asm.get(name,'')
        b=ir.get(name,'')
        yield [label,key,start[-6:],int(size,16),int(bool(a)),a.count('paddq'),
               len(re.findall(r'\bcall\s',a)),int(bool(b)),b.count('vector.reduce.add'),
               b.count('add <2 x i64>'),b.count('llvm.uadd.sat.v'),b.count('llvm.uadd.sat.i'),
               len(re.findall(r'load i32, .*align 1\b',b)),len(re.findall(r'^ +(?:tail )?(?:call|invoke) .*panic_bounds_check',b,re.M))]


def signals(stage):
    with (DATA/(stage+'-build.csv')).open() as f:
        rows=[r for row in csv.DictReader(f) for r in inspect(row)]
    bench.run.save(stage+'-signals','label part address bytes asm paddq calls ir reduce add2 vsat sat load32align1 bounds',rows)


if __name__=='__main__':
    signals(sys.argv[1])
