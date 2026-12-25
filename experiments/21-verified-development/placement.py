"""Supplemental layout sensitivity, separate from scoring. Reuse the measured C."""
from performance import *
symbols={'flat':'l_execute___redArg','drain':'l_execute___redArg',
         '1Aflat-5':'l_RingFIFO_process','2Adrain-2':'l_Ring_run___redArg',
         '2Adrain-7':'l_Ring_groups___redArg'}
pairs=[('flat','1Aflat-5'),('drain','2Adrain-2'),('drain','2Adrain-7')]
def prepare(key,pad):
    d=W/'native'/key
    if '-' in key:
        k,n=key.split('-')
        info=load(runpath(k)/f'build{n}.json')
    else:info=load(D/'controls'/(key+'.json'))
    for f in ['Spec.c','Solution.c','Main.c']:assert sha((d/f).read_bytes())==info['files'][f]
    dest=W/'native'/f'layout-{key}-{pad}'
    dest.mkdir(exist_ok=True)
    (dest/'pad.c').write_text(f'__asm__(".text\\n.balign 16\\n.global layout_pad\\nlayout_pad:\\n.fill {pad},1,0x90");\n')
    r=execin(dest,['leanc','-O3',str(d/'Spec.c'),'pad.c','-Wl,-u,layout_pad',str(d/'Solution.c'),str(d/'Main.c'),'-o','bench'])
    assert not r.returncode,r.stdout[:500]
    binary=dest/'bench'
    sym=symbols[key]
    line=next(l for l in sp.check_output(['nm','-S',binary],text=True).splitlines() if l.endswith(' '+sym))
    addr,size=[int(x,16) for x in line.split()[:2]]
    return dict(binary=sha(binary.read_bytes()),address=addr,size=size,symbol=sym)
def collect():
    pads=[0,16,32,48]
    meta={k:[prepare(k,p) for p in pads] for k in symbols}
    for k,v in meta.items():
        assert len({m['address']%64 for m in v})==4,(k,v)
        assert len({m['size'] for m in v})==1
    os.sched_setaffinity(0,{4})
    rng=random.Random(2109)
    rows=[]
    for j in range(8):
        sums={s:oracle(s,7821+j,512,128) for s in ('flat','drain')}
        for s,k,p in rng.sample([(s,k,p) for s,k in pairs for p in pads],len(pads)*len(pairs)):
            times={}
            for key in rng.sample([s,k],2):
                chk,t=run(f'layout-{key}-{p}',7821+j,512,128)
                assert chk==sums[s]
                times[key]=t
            rows.append(dict(rep=j,ref=s,id=k,pad=p,ns=times))
    gz(D/'placement.json.gz',dict(meta=meta,rows=rows))
def summary():
    data=unpack(D/'placement.json.gz')
    for s,k in pairs:
        print(k,'address mod 64',[m['address']%64 for m in data['meta'][k]])
        for p in [0,16,32,48]:
            ns=[r['ns'] for r in data['rows'] if r['rep'] and r['id']==k and r['pad']==p]
            print(p,*(round(st.median(t[k][i]/t[s][i] for t in ns),3) for i in range(4)))
if __name__=='__main__':
    if '--show' not in sys.argv:collect()
    summary()
