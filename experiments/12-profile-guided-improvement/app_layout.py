"""Separate relinks on the same input and trained source."""
from app_measure import *

PADS=[4,52]


def prepare():
    for a in 'ABCD':
        meta=load('app-'+a)
        src=meta.get('src','rg')
        flags=meta.get('build',meta)['flags'].replace('$W',str(WORK))
        for n in PADS:
            label=a+str(n)
            reset(folder(label))
            buildinfo=cargo(WORK/src,binary(label),'rg',flags,
                            ['-C','link-arg=-Wl,--build-id=0x'+'12'*n])
            record('app-'+label,dict(base=a,build=buildinfo,metrics=metrics(binary(label))))


if __name__=='__main__':
    if '--analyse' not in sys.argv and '--ready' not in sys.argv:
        prepare()
    for n in PADS:
        stage('rg-layout'+str(n),'first',[a+str(n) for a in 'ABCD'],
              [(x+str(n),y+str(n)) for x,y in FACTOR])
