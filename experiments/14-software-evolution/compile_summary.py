from score import *
def summarize(dest):
    rows=[]
    b=builds(dest)
    def vec(a,m,k):
        return np.array([b[i,a,m][k] for i in range(51)])
    for m in ('dev','release'):
        for a in 'ABC':
            wall=vec(a,m,'wall')
            cpu=vec(a,m,'user')+vec(a,m,'sys')
            sizes=vec(a,m,'text')
            repeats=[i for i in range(1,51) if b[i,a,m]['sha']==b[i-1,a,m]['sha']]
            noops=[i for i in range(1,51) if not b[i,a,m]['crates']]
            rows.append([m,a,*np.round([wall.sum(),cpu.sum(),wall[0],np.median(wall[1:]),wall[1:].max(),
                        wall[repeats].sum()],4),len(noops),len(repeats),len(set(vec(a,m,'sha'))),
                        max(vec(a,m,'rss_kib')),min(sizes),max(sizes)])
    table(dest,'build-summary','mode arm wall cpu initial median_change max_change identical_s no_compilation identical unique max_kib min_text max_text',rows)
    rows=[]
    for i in (0,25,50):
        for a in 'ABC':
            l=b[i,a,'release']
            r=b[i,a,'repeat']
            rows.append([i,a,int(l['sha']==r['sha']),l['wall'],r['wall'],round(r['wall']-l['wall'],5)])
    table(dest,'repeat-builds','step arm identical primary_s repeat_s delta_s',rows)
    # Treat the largest absolute observed repeat difference in a pair of builds
    # as a hypothetical systematic error per deployment, in either direction.
    rows=[]
    for pair in PAIRS:
        x,y=pair
        def delta(i,m):return b[i,y,m]['wall']-b[i,x,m]['wall']
        errors=[delta(i,'repeat')-delta(i,'release') for i in [0,25,50]]
        for freq in [1,5]:
            n=len(range(0,51,freq))
            clean=sum(delta(i,'release') for i in range(0,51,freq))
            dev=sum(delta(i,'dev') for i in range(51))
            pad=n*max(map(abs,errors))
            rows.append([pair,freq,*np.round([dev,clean,*errors,clean-pad,clean+pad],5)])
    table(dest,'build-sensitivity','pair every dev clean diff0 diff25 diff50 min_clean max_clean',rows)
if __name__=='__main__':summarize(D)
