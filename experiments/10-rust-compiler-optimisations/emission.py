"""Cross-check the two linked copies when requesting extra MIR and IR."""
from matrix import WORK, DATA, bench
from review import read
from signs import functions, part


def crosscheck():
    rows=[]
    for f in sorted(DATA.glob('*-build.csv')):
        for r in read(f.stem):
            if 'emit' not in r or r['binary']==r['emit']:
                continue
            label=r['label']
            assert label.endswith('-release')
            d=WORK/label
            normal,extra=functions(d),functions(d,'emitted-asm')
            for region in sorted({part(k) for k in normal.keys() | extra.keys()}):
                def summary(asm):
                    bodies=[body for k,body in asm.items() if part(k)==region]
                    code=''.join(bodies)
                    return [len(bodies),len(code.splitlines()),code.count('paddq'),code.count('call')]
                rows.append([label,region,*summary(normal),*summary(extra)])
    bench.run.save('emission','label region symbols lines adds calls extra_symbols extra_lines extra_adds extra_calls',rows)


if __name__=='__main__':
    crosscheck()
