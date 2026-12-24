"""Exact witnesses for the deployed flag combinations, plus strategy observations."""
from prepare import *
import tempfile
MODES={'R':('R','auto'),'M':('M','auto'),'F':('R','map')}
FLAGS={'auto':[],'map':['--mmap'],'read':['--no-mmap']}
def check(i,mode,root):
    a,flag=MODES[mode]
    exe=binary(i,a)
    def invoke(flags,needle='MARKER',path='src',trace=False):
        p=sp.run([exe,*BASE,*flags,*(['--trace'] if trace else []),needle,path],
                 env=replay.ENV,cwd=root,capture_output=True)
        return p.returncode,p.stdout,p.stderr
    tests={}
    expected=b'src/ends:2\nsrc/long:1\nsrc/short:1\n'
    for name,flags in [('job',FLAGS[flag]),('on',['--mmap']),('off',['--no-mmap']),
                       ('on_off',['--mmap','--no-mmap']),('off_on',['--no-mmap','--mmap'])]:
        result=invoke(flags)
        assert result==(0,expected,b''),result
        code,out,trace=invoke(flags,trace=True)
        assert code==0 and out==expected
        counts=[trace.count(x) for x in [b'searching via memory map',b'searching using generic reader']]
        mapped=mode!='R' if name=='job' else flags[-1]=='--mmap'
        # Empty mappings can fall back to a read, depending on memmap2.
        empty=b'src/empty"): searching via memory map' in trace
        assert sum(counts)==5 and counts[0]==(4+int(empty) if mapped else 0),(i,counts,trace[:800])
        tests[name]=counts
    assert invoke(FLAGS[flag],'absent')==(1,b'',b'')
    err=invoke(FLAGS[flag],path='missing')
    assert err[0]==2 and not err[1] and b'missing' in err[2]
    return dict(error=digest(err[2]),output=digest(expected),paths=tests)
def validate():
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        root=Path(tmp)
        s=root/'src'
        s.mkdir()
        for name,buf in [('empty',b''),('ends',b'MARKER\r\nother\nMARKER'),('long',b'z'*131071+b'MARKER\n'),
                         ('short',b'MARKER'),('miss',b'no\n')]:
            (s/name).write_bytes(buf)
        records=[]
        for i in STEPS:
            errors=set()
            for mode in MODES:
                start=time.monotonic()
                r=check(i,mode,root)
                r.update(step=i,mode=mode,seconds=time.monotonic()-start,sha=sha(binary(i,MODES[mode][0])))
                errors.add(r['error'])
                records.append(r)
            assert len(errors)==1
        dump(D/'checks.json',records)
if __name__=='__main__':validate()
