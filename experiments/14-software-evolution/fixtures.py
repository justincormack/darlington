from common import *
import tempfile
def fixture(exe):
    with tempfile.TemporaryDirectory(dir=W) as t:
        root=Path(t)
        for name,b in [('one/.git/info/exclude',b'skip\n'),('one/.gitignore',b'drop\n'),
            ('one/src/.ignore',b'ignore\n'),('one/src/.rgignore',b'local\n'),
            ('two/.git',b'gitdir: bad\n'),('two/line',b'hit\n'),
            ('three/.git',b'gitdir: '+os.fsencode(root/'work')+b'\n'),
            ('work/commondir',os.fsencode(root/'common')+b'\n'),
            ('common/info/exclude',b'blocked\n'),('three/blocked',b'hit\n'),('three/ok',b'hit\n'),
            ('one/src/odd\udcff',b'hit\n'),('one/src/empty',b''),('one/src/binary',b'a\0hit\n'),
            ('one/src/ü',b'hit\n'),('one/src/a b',b'hit\nno\nhit\n')]+[
                ('one/src/'+x,b'hit\n') for x in ['skip','drop','ignore','local','keep']]:
            f=root/name
            f.parent.mkdir(exist_ok=True,parents=True)
            f.write_bytes(b)
        (root/'four').mkdir()
        (root/'four/.git').symlink_to('missing')
        (root/'four/f').write_text('hit\n')
        results=[]
        for args in [['-n','hit','one'],['--no-require-git','hit','one'],
                     ['--files','one'],['--no-ignore','-l','hit','one'],
                     ['--no-ignore-vcs','hit','one'],['--hidden','hit','one'],
                     ['-g','*','-n','hit','one'],['-c','hit','two','three','four'],
                     ['-a','hit','one/src/binary'],['xmissing','one'],['hit','missing'],
                     ['--ignore-file','one/.gitignore','hit','one'],['-i','HIT','three']]:
            p=sp.run([exe,'--no-config','-j1','--color','never',*args],cwd=root,env=ENV,capture_output=True)
            if len(results)==0:
                assert b'keep' in p.stdout and not any(k in p.stdout for k in [b'skip',b'drop',b'ignore',b'local'])
            results.append((p.returncode,p.stdout,p.stderr))
        return [(a,digest(b),digest(c)) for a,b,c in results]
if __name__=='__main__':
    arms=sys.argv[1:]
    rr={}
    for a in arms:
        rr[a]=fixture(W/a)
        assert rr[a]==rr[arms[0]],a
    dump(D/'fixtures.json',rr)
