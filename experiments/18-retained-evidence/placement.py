"""Post hoc dense check at the four linker-note placements used in 17."""
from evaluate import *
import re
keys=['s14','s30','s28','copy','marks']
pads=[4,20,36,52]

def info(exe):
    dump=sp.check_output(['objdump','-Cd','--no-show-raw-insn',exe],text=True)
    code={}
    for name in ['main::main','main::update::apply']:
        if name.endswith("apply") and f" <{name}>:" not in dump:continue
        a,s=dump.split(f' <{name}>:\n')
        start=int(a.splitlines()[-1],16)
        body=[]
        for line in s.split('\n\n')[0].splitlines():
            op=line.split(':',1)[1].split('#')[0].strip()
            op=re.sub(r'-?0x[0-9a-f]+\(%rip\)','off(%rip)',op)
            body.append(re.sub(r'[0-9a-f]+ <','addr <',op))
        code[name]=[hex(start),hashlib.sha256('\n'.join(body).encode()).hexdigest()]
    return dict(sha=sha(exe),code=code)
def experiment():
    bins={}
    sites={}
    for k in keys:
        d=W/'bench/dense'/k
        sites[k]={'base':info(d/'run')}
        for pad in pads:
            exe=d/str(pad)
            sp.run(['rustc','+1.99.1','--edition=2024','-O','main.rs','-o',exe,
                '-C','link-arg=-Wl,--build-id=0x'+'10'*pad],cwd=d,check=True)
            sites[k][str(pad)]=info(exe)
            bins[k,pad]=exe
    rows=[]
    os.sched_setaffinity(0,{4})
    rng=random.Random(1847)
    for j in range(10):
        for pad,g in rng.sample([(n,i) for n in pads for i in range(2)],8):
            times={}
            hashes=set()
            order=rng.sample(keys,len(keys))
            for k in order:
                ns,h=map(int,sp.check_output([bins[k,pad],*map(str,jobs['dense'][g])]).split())
                times[k]=ns
                hashes.add(h)
            assert len(hashes)==1
            rows.append(dict(pad=pad,geometry=g,round=j,ns=times,order=order,hash=hashes.pop()))
    save(D/'layout.json',dict(sites=sites,rows=rows))
def compare():
    data=load(D/'layout.json')
    for k,builds in data['sites'].items():
        assert builds['base']['sha']==load(D/'checks.json')['dense'][k]['binary']
        for region in builds['base']['code']:
            assert len({int(b['code'][region][0],16)%64 for b in builds.values()})==4
            assert len({b['code'][region][1] for b in builds.values()})==1
    for pad in pads:
        for g in range(2):
            rows=[x for x in data['rows'] if x['pad']==pad and x['geometry']==g]
            assert [x['round'] for x in rows]==list(range(10))
            assert {x['hash'] for x in rows}=={r['hash'] for r in load(D/'times.json') if
                                                r['task']=='dense' and r['geometry']==g}
            ratios=[st.median(x['ns']['s30']/x['ns'][k] for x in rows[1:]) for k in keys]
            yield [pad,g,*ratios]
if __name__=='__main__':
    experiment()
    print(keys,*compare(),sep='\n')
