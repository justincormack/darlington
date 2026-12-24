from measure import *
def sibling():
    return list(map(int,next(x for x in Path('/proc/stat').read_text().splitlines() if x.startswith('cpu12 ')).split()[1:9]))
def quiet():
    for i in range(120):
        if float(Path('/proc/pressure/cpu').read_text().split()[1].split('=')[1])<2:return
        time.sleep(1)
    raise RuntimeError('Host contention')
def measure(i,arms,tag='timings'):
    output=D/tag/f'{i:02}.json'
    hashes={a:sha(p) for a,p in arms.items()}
    if output.exists():
        assert hashes==load(output)['sha']
        return
    quiet()
    print(i,tag,time.strftime('%T'),flush=True)
    r=dict(step=i,sha=hashes,truth={},rounds=[])
    for a,exe in arms.items():
        truth=[query(exe,g,k,True) for g in ['reserve','reserve2'] for k in range(3)]
        r['truth'][a]=dict(cases=truth,witness=witness(exe))
        assert r['truth'][a]==r['truth']['A']
    rng=random.Random(151500+i)
    for j in range(10):
        order=rng.sample(list(arms),len(arms))
        t=sibling()
        times={a:[query(arms[a],g,k) for g in ['reserve','reserve2'] for k in range(3)] for a in order}
        d=[x-y for x,y in zip(sibling(),t)]
        if j:r['rounds'].append(dict(order=order,ns=times,sibling=d))
    dump(output,r)
def verify():
    for name,item in load(D/'inputs.json').items():
        assert identity(files(W/name))==item['hash']
if __name__=='__main__':
    verify()
    for i in random.Random(15001).sample(range(31),31):
        arms={a:binary(i,a) for a in 'ABC'}
        for a,exe in arms.items():assert sha(exe)==load(buildfile(i,a,'release'))['sha']
        measure(i,arms)
