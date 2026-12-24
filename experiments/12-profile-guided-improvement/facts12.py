"""Cross-check the source mechanism separately from elapsed time."""
from app12 import *


def observe(tag,group,arms):
    calls=[]
    code=[]
    counts=[]
    for a in arms:
        exe=binary(a)
        assert sha(exe)==load('app-'+a)['metrics']['binary']
        for i in range(4):
            t=WORK/'calls'
            p=sp.run(['strace','-c','-o',t,*args(exe,group,i)],cwd=WORK/group,
                     env=ENV,stdout=sp.DEVNULL,stderr=sp.PIPE)
            assert p.returncode==int(i==1) and not p.stderr
            m={}
            for s in t.read_text().splitlines():
                f=s.split()
                if len(f)>=5 and f[3].isdigit(): m[f[-1]]=int(f[3])
            calls.append([a,i,*[m.get(k,0) for k in ('readlink','getcwd','statx','read','write','total')]])
        for line in run(['nm','-CS',exe]).splitlines():
            f=line.split(maxsplit=3)
            if len(f)!=4 or f[2] not in ('t','T'): continue
            if any(f[3].endswith(n) for n in ('::as_hyperlink','::matched_dir_entry',
                    'HyperlinkPath>::from_path','dir::create_gitignore::<&str>')):
                code.append([a,f[3],f[0],int(f[0],16)%64,int(f[1],16)])
        prof=folder(a)/'counts'
        if prof.exists():
            for name,c in re.findall(r'^  (\S+):\n    Hash: .*\n    Counters: .*\n    Block counts: \[(.*)\]',prof.read_text(),re.M):
                if name.endswith(('12as_hyperlink','13HyperlinkPath9from_path','17matched_dir_entry')):
                    counts.append([a,name,c])
        log=folder(a)/'rg.log'
        if log.exists():
            assert not re.search(r'^.*warning:.*(?:profile.*(?:missing|mismatch|out of date)|hash mismatch)',
                                 log.read_text(),re.M|re.I)
    save(tag+'-calls','arm query readlink getcwd statx read write total',calls)
    save(tag+'-linked','arm symbol address mod64 bytes',code)
    save(tag+'-counts','arm function blocks',counts)


if __name__=='__main__':
    observe(sys.argv[1],sys.argv[2],sys.argv[3:])
