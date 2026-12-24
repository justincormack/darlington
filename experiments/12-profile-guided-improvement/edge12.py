"""Observe actual release applications, including retained and changed interfaces."""
from app12 import *


def fixtures():
    d=WORK/'edge'
    reset(d)
    (d/'sample').write_bytes('match café\n\n'.encode()+b'bad \xff match\n'+b'x'*90000+b' match\n')
    (d/'bin').write_bytes(b'\0match\n')
    (d/'empty').touch()
    (d/'skip').write_text('match\n')
    (d/'.git').mkdir()
    (d/'.gitignore').write_text('skip\n')
    (d/'sub').mkdir()
    (d/'sub'/'.ignore').write_text('ignore\n')
    (d/'sub'/'ignore').write_text('match\n')
    (d/'sub'/'keep').write_text('match\n')
    (d/'sub'/'drop').write_text('match\n')
    (d/'sub'/'.rgignore').write_text('drop\n')
    return d


def edges(exe,d):
    rows=[]
    for i,flags in enumerate([
        ['-Hn','match','sample'],['-Hn','missing','sample'],['match','missing-file'],
        ['-a','match','bin'],['match','bin'],['--json','match','sample'],
        ['--files','--sort','path','.'],['-l','--sort','path','match','.'],
        ['-c','match','sample'],['--no-ignore','-l','--sort','path','match','.'],
        ['--color','always','--hyperlink-format','default','-Hn','match','sample'],
        ['--color','always','--hyperlink-format','default','-c','-H','match','sample'],
        ['--color','always','--hyperlink-format','default','--files','--sort','path','.'],
        ['--heading','-Hn','match','sample'],['match','empty'],
        ['--hyperlink-format','none','--color','always','-H','match','sample'],
        ['--ignore-file','missing','-Hn','match','sample'],
        ['-Hn','match','sample']]):
        cmd=[exe,'--threads','1','--no-config',*flags]
        if i==17:
            with open('/dev/full','wb') as sink:
                p=sp.run(cmd,cwd=d,env=ENV,stdout=sink,stderr=sp.PIPE)
            assert p.returncode!=0 and p.stderr
        else:
            p=sp.run(cmd,cwd=d,env=ENV,capture_output=True)
        b=p.stdout or b''
        if i==5:
            events=list(map(json.loads,b.splitlines()))
            for event in events:
                event["data"].pop("elapsed_total",None)
                event["data"].get("stats",{}).pop("elapsed",None)
            b=json.dumps(events,sort_keys=True).encode()
        if i==0:
            assert p.returncode==0 and len(b.splitlines())==3 and b'\xff' in b
        if i==1: assert p.returncode==1 and not b
        if i==2: assert p.returncode==2 and p.stderr
        if i==7: assert b.splitlines()==[b'./sample',b'./sub/keep'],b
        if i in (10,11,12): assert b'\x1b]8;' in b,(i,b[:80],p.stderr)
        if i==15: assert b'\x1b]8;' not in b
        rows.append((p.returncode,b,p.stderr))
    return rows


def verify(tag,arms):
    d=fixtures()
    expected=edges(binary('A'),d)
    rows=[]
    for a in arms:
        digest=sha(binary(a))
        actual=edges(binary(a),d)
        for i,(x,y) in enumerate(zip(actual,expected,strict=True)):
            assert x==y,(a,i,x[0],x[1][:50],x[2][:100])
            rows.append([a,digest,i,x[0],len(x[1]),hashlib.sha256(x[1]).hexdigest(),
                         hashlib.sha256(x[2]).hexdigest()])
    save(tag+'-edges','arm binary fixture exit bytes stdout stderr',rows)


if __name__=='__main__':
    verify(sys.argv[1],sys.argv[2:])
