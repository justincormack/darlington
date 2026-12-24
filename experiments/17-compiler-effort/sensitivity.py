"""Post hoc sensitivity. Never use these numbers to change the primary target."""
from score import *

def sensitivity(out,profiles):
    records=[]
    costs=read(out/'compile.csv')
    for a,ps in profiles.items():
        tag='main' if ps==BASIC else 'bridge'
        ns,keys,labels,_=matrix(a,tag,ps)
        times=geo(ns,2)
        ref=labels.index('O-release')
        assert STATES[0]=='clean'
        # A column is eligible only if it passes in all three source states.
        gates={
            'primary':np.median(times/times[:,:,ref,None],axis=1).max(axis=0),
            'fixed':np.median(times/times[0,:,ref][None,:,None],axis=1).max(axis=0),
            'each':np.median(ns/ns[:,:,:,ref,None],axis=1).max(axis=(0,1))}
        for j,k in enumerate(labels):
            v,p=k.split('-')
            obs=[c for c in costs if (c['app'],c['source'],c['profile'])==(a,v,p) and c['mode'] in STATES]
            assert len(obs)==3
            charge=sum(float(c['charged_ms']) for c in obs)
            replay=sum(float(c['replay_ms']) for c in obs)
            trials=[sum(load(dest(a,v,p,m,r))['wall_ns']/1e6 for m in STATES)+replay for r in range(3)]
            records.append([a,v,p,charge,min(trials),max(trials)])
            for x in gates.values():records[-1].extend([x[j],int(x[j]<=1.05)])
    table(out,'sensitivity','app source profile charged_ms trial_min_ms trial_max_ms worst_state primary worst_vs_clean fixed worst_case each',records)
if __name__=='__main__':
    from choose import decide
    sensitivity(D,decide(D))
