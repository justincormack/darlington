"""Diagnostic only. Vary grid linker notes as in Experiments 09 and 10."""
from score import *

notes=['plain','4','20','36','52']
def builds(mode):
    if mode=='clean':return ['O-release','O-middle','I-middle','D-middle']
    return [v+'-'+p for v in 'OID' for p in BASIC]

def prefix(mode):
    return 'placement' if mode=='caller' else 'threshold'

def site(exe):
    text=sp.check_output(['objdump','-Cd','--no-show-raw-insn',exe],text=True)
    rows={}
    for block in text.split('\n\n'):
        first,*rest=block.splitlines() or ['']
        if first.endswith('<activity_grid::rectangles>:'):
            name='rectangles'
        elif '<activity_grid::stream::<' in first and first.endswith(', false, false>>:'):
            name='stream'
        else:continue
        ops=[]
        for line in rest:
            s=line.split(':',1)[1].split('#')[0].strip()
            s=re.sub(r'-?0x[0-9a-f]+\(%rip\)','off(%rip)',s)
            s=re.sub(r'[0-9a-f]+ <','addr <',s)
            ops.append(s)
        rows[name]=[hex(int(first.split()[0],16)),digest('\n'.join(ops).encode())]
    assert len(rows)==2
    return dict(sha=sha(exe),**rows)

def paths(note,mode):
    return {k:(binary('grid',*k.split('-'),mode) if note=='plain' else W/'bin'/(('pad-' if mode=='caller' else 'limit-')+k+'-'+note)) for k in builds(mode)}

def prepare(mode):
    names=builds(mode)
    source=W/'pad-source'
    for k in names:
        v,p=k.split('-')
        target=W/'pad-target'
        if target.exists():shutil.rmtree(target)
        if source.exists():shutil.rmtree(source)
        shutil.copytree(tree('grid',v),source)
        if mode=='caller':edit('grid',source,mode)
        assert ident(source)==load(dest('grid',v,p,mode))['tree']
        for note in notes[1:]:
            cmd=cargo('grid',p)
            cmd[1]='rustc'
            cmd+=['--target-dir',W/'pad-target','--','-C','link-arg=-Wl,--build-id=0x'+'10'*int(note)]
            res=sp.run(cmd,cwd=source,env=ENV,capture_output=True)
            assert res.returncode==0,res.stderr[-1000:]
            shutil.copy2(W/'pad-target/release/activity-grid',paths(note,mode)[k])
        print(time.strftime('%T'),k,flush=True)

def verify_sites(sites,mode):
    for k in builds(mode):
        for region in ['rectangles','stream']:
            ref=sites['plain'][k][region][1]
            assert all(sites[n][k][region][1]==ref for n in notes), (k,region)
            assert len({int(sites[n][k][region][0],16)%64 for n in notes[1:]})==4, (k,region)

def evaluate(mode):
    names=builds(mode)
    from measure import quiet,sibling,grid_call,more,cases,intact
    meta={n:{k:site(f) for k,f in paths(n,mode).items()} for n in notes}
    if mode=='caller':meta['clean']={k:site(binary('grid',*k.split('-'),'clean')) for k in names}
    # Prevent timing a stale binary or a change of lowering as a placement control.
    verify_sites(meta,mode)
    intact('grid')
    for n in notes:
        for exe in paths(n,mode).values():assert more('grid',exe)==17
    os.sched_setaffinity(0,{4})
    quiet()
    rng=random.Random(17099)
    jobs=[(n,c) for n in notes for c in cases('grid')]
    rounds=[]
    for j in range(10):
        for n,c in rng.sample(jobs,len(jobs)):
            order=rng.sample(names,len(names))
            before=sibling()
            ns={k:grid_call(paths(n,mode)[k],c)[0] for k in order}
            rounds.append(dict(note=n,case=c,order=order,ns=ns,trial=j,
                sibling=[x-y for x,y in zip(sibling(),before)]))
        print(time.strftime('%T'),j,flush=True)
    save(D/(prefix(mode)+'.json'),dict(sites=meta,rounds=rounds))

def analyse_panel(out,mode,local):
    names=builds(mode)
    data=load(D/(prefix(mode)+'.json'))
    sites=data['sites']
    verify_sites(sites,mode)
    info=[]
    for n,rows in sites.items():
        assert sorted(rows)==sorted(names)
        for k,r in rows.items():
            if n in ['clean','plain']:
                assert r['sha']==load(dest('grid',*k.split('-'),'clean' if n=='clean' else mode))['sha']
            if local:
                exe=paths(n,mode)[k] if n!='clean' else binary('grid',*k.split('-'),'clean')
                assert r==site(exe)
            for region in ['rectangles','stream']:
                addr,h=r[region]
                info.append([n,k,region,addr,int(addr,16)%64,int(h==sites['plain'][k][region][1])])
    table(out,prefix(mode)+'-sites','note build region address mod64 same_as_plain',info)
    rows=[]
    jobs=sorted(load(D/'inputs.json')['grid'])
    times={}
    for r in data['rounds']:
        assert sorted(r['ns'])==sorted(r['order'])==sorted(names)
        assert all(t>0 for t in r['ns'].values())
        times[r['note'],r['trial'],r['case']]=r['ns']
    assert len(times)==len(data['rounds'])==300
    draws=np.random.default_rng(1741).integers(0,9,(10000,9))
    for n in notes:
        t={k:geo(np.array([[times[n,j,c][k] for c in jobs] for j in range(1,10)]),1) for k in names}
        if mode=='clean':
            for v in 'OID':
                q=np.sort(t[v+'-middle']/t['O-release'])
                rows.append([n,v,*q[[1,4,7]],int(q[4]<=1.05)])
            continue
        for v in 'ID':
            for a,b in zip(BASIC,BASIC[1:]):
                rows.append([n,v,a,b,*contrast(t['O-'+b]/t['O-'+a],t[v+'-'+b]/t[v+'-'+a],draws)])
    if mode=='clean':return table(out,'threshold','note source second median eighth pass',rows)
    table(out,'placement-effects','note source start end orig_ratio new_ratio interaction low high change',rows)

def analysis(out,local=False):
    for mode in ['caller','clean']:
        analyse_panel(out,mode,local)

if __name__=='__main__':
    for mode in sys.argv[1:] or ['caller','clean']:
        assert mode in ['caller','clean']
        prepare(mode)
        affinity=os.sched_getaffinity(0)
        evaluate(mode)
        os.sched_setaffinity(0,affinity)
        analyse_panel(D,mode,False)
