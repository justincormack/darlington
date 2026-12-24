from score15 import *

def extra(out):
    controls=[]
    layouts=[]
    for i in [0,14,15,30]:
        guard=load(D/f'prevent-{i:02}.json')
        bindings={a:load(buildfile(i,a,'release'))['sha'] for a in 'ABC'}
        bindings['P']=guard['sha']
        t=times(i,'prevent','ABCP',bindings)
        for mix,keys in MIX.items():
            v=t[:,:,keys].sum(axis=2)
            for pair in ['AB','AC','AP','BP']:
                x,y=['ABCP'.index(a) for a in pair]
                ratio=np.sort(v[:,y]/v[:,x])
                controls.append([i,mix,pair,*np.round(ratio[[1,4,7]],6)])
    for i in [0,15,30]:
        info=load(D/f'offsets-{i:02}.json')
        arms=['A','B','As16','Bs16','As48','Bs48']
        t=times(i,'offset',arms,{a:info[a]['sha'] for a in arms})
        for j,shift in enumerate([0,16,48]):
            a,b=arms[2*j:2*j+2]
            addr=[info[k]['addr'] for k in [a,b]]
            assert addr==[info[k]['addr']+shift for k in 'AB']
            for mix,keys in MIX.items():
                v=t[:,:,keys].sum(axis=2)
                q=np.sort(v[:,2*j+1]/v[:,2*j])
                layouts.append([i,shift,addr[0]%64,addr[1]%64,mix,*np.round(q[[1,4,7]],6)])
    table(out,'prevention','step mix pair second median eighth',controls)
    table(out,'layout','step shift A_mod64 B_mod64 mix second median eighth',layouts)
if __name__=='__main__':extra(D)
