"""Challenge the resource annotations and exercise the actual logging callback."""
from tools11 import DATA,HERE,WORK,compiler,run,sha,save,read
import shutil

def allocation():
    rows,logs=[],[]
    for case,module,functions in [
        ('B3-view','window',['update']),
        ('C3-local','window',['update']),
        ('C3-edit','window',['update']),
        ('C3-edit','raw',['boundary','raw']),
        ('B3-edit','reductions',['sum','store'])]:
        d=WORK/(case+'-normal')
        cmd=compiler('B')+['-O3','-zero-alloc-check','all']
        for f in functions:
            for level in ['normal','strict']:
                attr='[@zero_alloc'+(' strict' if level=='strict' else '')+']'
                text=(d/(module+'.ml')).read_text()
                assert 'let '+f+' ' in text
                (d/'resource.ml').write_text(text.replace('let '+f+' ','let'+attr+' '+f+' '))
                p=run(cmd+['-opaque','-c','resource.ml'],d,check=False)
                expected_failure=(module=='reductions' and f=='sum') or (case=='C3-edit' and f=='update')
                assert bool(p.returncode)==expected_failure,(case,f,level,p.stderr)
                if p.returncode:
                    assert 'Annotation check for zero_alloc' in p.stderr,p.stderr
                    logs+=[' '.join([case,f,level]),p.stderr.rstrip()]
                rows.append([case,module,f,level,p.returncode,sha(d/'resource.ml')])
    d=WORK/'B3-edit-normal'
    for level in ['normal','strict']:
        attr='[@zero_alloc'+(' strict' if level=='strict' else '')+']'
        (d/'resource.ml').write_text('let'+attr+' exceptional x = if x < 0 then raise (Failure (string_of_int x)) else x\n')
        p=run(cmd+['-c','resource.ml'],d,check=False)
        assert p.returncode and 'allocation of 24 bytes' in p.stderr,p.stderr
        if p.returncode:
            logs+=['exceptional '+level,p.stderr.rstrip()]
        rows.append(['B3-edit','resource','exceptional',level,p.returncode,sha(d/'resource.ml')])
    save('allocation','case module function level exit source',rows)
    (DATA/'allocation.txt').write_text('\n'.join(logs)+'\n')


def regression():
    # Per-pass overhead and slope from the same dynamic test in every arm.
    for r in read('kernel-summary'):
        if r['label'] in ('A-packed','B3-packed','C3-packed'):
            op=r['op']
            if op in ('direct','boundary','raw','slot','call'):
                words=3+{'slot':3,'call':3*int(r['calls'])}.get(op,0)
                assert float(r['min'])==float(r['max'])==words,r
    for stage in ('views','edits'):
        rows=read(stage+'-cases')
        dense={r['source']:float(r['words']) for r in rows if r['mode']=='distinct'
               and r['split']=='even' and r['stride']==('19' if stage=='views' else '1')}
        if stage=='views':
            for a in ['A','B3']:
                assert dense[a+'-view-pair']-dense[a+'-packed-pair']==48
            assert dense['C3-local-pair']==dense['B3-packed-pair']
        else:
            for a in ['A','B3','C3']:
                assert dense[a+'-retain-pair']-dense[a+'-edit-pair']==98340


def logtest():
    rows=[]
    for a in ['A','B3','C3']:
        d=WORK/(a+'-retain-normal')
        cmd=compiler('A' if a=='A' else 'B')+([] if a=='A' else ['-O3'])
        modules=['cells','observer','window','raw' if a=='C3' else 'reductions','grid']
        shutil.copy(HERE/'refill.ml',d/'refill.ml')
        run(cmd+[m+'.cmx' for m in modules]+['refill.ml','-o','refill'],d)
        out=run([d/'refill'],d).stdout.strip()
        assert out=='100'
        rows.append([a,out,sha(d/'refill')])
    save('refill','arm reports binary',rows)


if __name__=='__main__':
    regression()
    allocation()
    logtest()
