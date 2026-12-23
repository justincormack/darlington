"""Independent checks of batch checksums and the diagnostic event stream."""
import csv
from functools import cache
from bench import DATA, schedules, check_events

MASK = 2**64-1


@cache
def initial(n,kind,count):
    total = 0
    for seed in range(42,42+count):
        state = seed
        h = 0
        for _ in range(n):
            state = (6364136223846793005*state+1442695040888963407)&MASK
            x = state if kind=='random' else (0 if kind=='zero' else MASK)
            h = (31*h+x)&MASK
        total += h
    return total&MASK


@cache
def delta(n, indices):
    # A snapshot adds one per distinct index. This is linear modulo 2^64.
    return sum(pow(31,n-i-1,2**64) for i in set(indices))&MASK


def verify():
    cases = {(s,n,len(idx),o,v):tuple(idx) for s,n,o,v,idx in schedules()}
    for file in ['O1','O3','probes']:
        seen = set()
        with (DATA/(file+'.csv')).open() as f:
            for r in csv.DictReader(f):
                n, w, v = int(r['n']), int(r['writes']), r['values']
                k = (r['split'],n,w,r['order'],v,r['owner'],r['mode'])
                idx = cases[k[:5]]
                assert (k,r['round']) not in seen
                seen.add((k,r['round']))
                count = int(r['reps'])+3
                old = initial(n,v,count)
                if file=='probes':
                    check_events(k,r['events'].split(),count)
                if k[-1]=='validate':
                    expected = count*(2 if len(set(idx))==w else 1)
                else:
                    expected = (old+count*delta(n,idx))&MASK
                assert int(r['value'])==expected and int(r['original'])==(old if k[5]=='shared' else 0),k
        assert len(seen)==272*(1 if file=='probes' else 14)
        print(file,len(seen),'passed')


if __name__=='__main__':
    verify()
