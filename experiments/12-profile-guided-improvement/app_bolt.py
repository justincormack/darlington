"""Reorder only after linking each exact release parent with relocations."""
from app12 import *
from postlink import bolt


def post(a,mix):
    meta=load('app-'+a)
    src=meta.get('src','rg')
    opts=meta.get('build',meta)
    flags=opts['flags'].replace('$W',str(WORK))
    p=a+'r'
    b=a+'b'
    reset(folder(p))
    reset(folder(b))
    info=cargo(WORK/src,binary(p),'rg',flags,['-C','link-arg=-Wl,--emit-relocs'])
    record('app-'+p,dict(base=a,build=info,metrics=metrics(binary(p))))
    check(binary(p),'dev')
    result=bolt(binary(p),binary(b),['python3','app12.py','train',p,mix])
    check(binary(b),'dev')
    record('app-'+b,dict(base=p,training=mix,metrics=metrics(binary(b)),**result))


if __name__=='__main__':
    for a in sys.argv[2:]:
        post(a,sys.argv[1])
