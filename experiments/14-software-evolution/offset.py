"""The build IDs did not vary low address bits. Force two shifts of the code section."""
from placement import *
import re
def inspect_offset(i):
    meta={}
    for a in 'AB':
        exe=binary(i,a)
        base=address(exe)
        meta[a]=dict(sha=sha(exe),addr=base)
        source(i,a,W/'clean')
        text=int(re.search(r'\.text\s+PROGBITS\s+([0-9a-f]+)',run('readelf','-SW',exe).decode())[1],16)
        for shift in [16,48]:
            name=a+'s'+str(shift)
            dest=binary(i,name)
            option='link-arg=-Wl,--section-start=.text='+hex(text+shift)
            run('cargo','rustc','--release','--bin','rg','--locked','--offline','-j8',
                '--target-dir',W/'empty','--','-C',option,cwd=W/'clean')
            shutil.copy2(W/'empty/release/rg',dest)
            actual=address(dest)
            print(i,a,base,actual,actual-base,flush=True)
            assert actual==base+shift
            meta[name]=dict(sha=sha(dest),addr=actual,option=option)
    dump(D/f'offsets-{i:02}.json',meta)
def summarize_offsets(folder,local=False):
    rows=[]
    for i in [0,25,50]:
        meta=load(D/f'offsets-{i:02}.json')
        r=load(D/'offset'/f'{i:02}.json')
        for a,v in meta.items():
            assert v['sha']==r['sha'][a] and r['truth'][a]==r['truth']['A']
            if local:assert v['sha']==sha(binary(i,a)) and v['addr']==address(binary(i,a))
        for shift in [0,16,48]:
            suffix=('s'+str(shift)) if shift else ''
            a,b='A'+suffix,'B'+suffix
            assert all(meta[k+suffix]['addr']==meta[k]['addr']+shift for k in 'AB')
            ratios=sorted(sum(x['times'][b])/sum(x['times'][a]) for x in r['rounds'])
            rows.append([i,shift,meta[a]['addr']%64,meta[b]['addr']%64,
                         *[round(ratios[j],5) for j in [1,4,7]]])
    table(folder,'offset','step shift A_mod64 B_mod64 second median eighth',rows)
if __name__=='__main__':
    for i in [50,25,0]:inspect_offset(i)
    for i in [0,25,50]:
        trial(i,'offset',{a:binary(i,a) for a in ['A','B','As16','Bs16','As48','Bs48']})
    summarize_offsets(D,True)
