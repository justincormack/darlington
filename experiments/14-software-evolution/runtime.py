from builds import *
def sibling():
    return list(map(int,next(line for line in Path('/proc/stat').read_text().splitlines() if line.startswith('cpu12 ')).split()[1:9]))
def idle():
    for attempt in range(120):
        if float(Path('/proc/pressure/cpu').read_text().split()[1].split('=')[1])<2: return
        time.sleep(1)
    raise RuntimeError('CPU contention, resume later')
def trial(i,tag,arms,repetitions=9):
    dest=D/tag/f'{i:02}.json'
    if dest.exists():
        assert load(dest)['sha']=={a:sha(p) for a,p in arms.items()}
        return
    idle()
    print(tag,i,time.strftime('%T'),flush=True)
    hashes={a:sha(p) for a,p in arms.items()}
    checked={a:[query(p,'reserve',j,True) for j in range(5)] for a,p in arms.items()}
    matches={a:checked[a]==checked['A'] for a in arms}
    rng=random.Random(140400+i)
    rows=[]
    # Output verification above also warms all paths. Add a timed-style warm-up.
    for a in arms:
        for j in range(5):query(arms[a],'reserve',j)
    for r in range(repetitions):
        order=rng.sample(list(arms),len(arms))
        start=sibling()
        times={a:[query(arms[a],'reserve',j) for j in range(5)] for a in order}
        delta=[x-y for x,y in zip(sibling(),start)]
        rows.append(dict(order=order,times=times,sibling=delta))
    dump(dest,dict(step=i,sha=hashes,truth=checked,valid=matches,rounds=rows))
    assert all(matches.values())
if __name__=='__main__':
    assert len(list((D/'steps').glob('*.json')))==51
    assert sha(W/'reserve.json')==load(D/'partitions.json')['reserve']
    assert all(sha(W/'reserve'/p)==h for p,h in load(W/'reserve.json')['files'].items())
    for i in random.Random(1414).sample(range(51),51):
        arms={a:binary(i,a) for a in 'ABC'}
        assert all(sha(p)==load(buildfile(i,a,'release'))['sha'] for a,p in arms.items())
        trial(i,'runtime',arms)
