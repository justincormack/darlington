"""New seeds, shuffled complete blocks of portfolios sharing all 16 inputs."""
import csv
import datetime
import hashlib
import json
import os
import random
import subprocess
import time
from pathlib import Path

from evaluate import CPU, MIX, build, close, cpu, launch, measure, run, ticks

BATCHES = [393241, 1578211]
INDIVIDUAL = [192307, 937121]

def freeze():
    submitted = json.loads(Path('../data/plans.json').read_text())
    assert sorted(json.loads(Path('targets.json').read_text())) == sorted(submitted['screen'])
    assert submitted['unchanged'] == [] and sorted(submitted['all']) == sorted(MIX)
    canonical, aliases = {}, {}
    for label, fast in submitted.items():
        assert set(fast) <= set(MIX) and len(fast) == len(set(fast))
        aliases[label] = canonical.setdefault(tuple(sorted(fast)), label)
    return dict(aliases=aliases, plans={label: ids for ids,label in canonical.items()},
                sites=MIX, batches=BATCHES, individual=INDIVIDUAL,
                sha256={f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
                        for f in ('../data/plans.json','targets.json','confirm.py')})

def bench(out, link, batch, plans):
    rng = random.Random(batch)
    proc = launch(link)
    arms = dict(base=[], **plans)
    for i in range(11):
        mode = 'warmup' if i == 0 else 'fresh' if i == 10 else 'warm'
        seeds = [rng.getrandbits(64) for s in MIX]
        expected = None
        for j, name in enumerate(rng.sample(list(arms), len(arms))):
            before = ticks()
            a = run(None if mode == 'fresh' else proc, link, MIX, arms[name], seeds)
            active = ticks() - before
            if expected is None:
                expected = a[3::2]
            assert a[3::2] == expected
            out.writerow([link, batch, mode, i, j, name, active, *a[:2],
                          *(' '.join(map(str, seq)) for seq in
                            (seeds, a[2::2], a[3::2]))])
    close(proc)

if __name__ == '__main__':
    meta = freeze()
    Path('freeze.json').write_text(json.dumps(meta, indent=2)+'\n')
    plans = {s: ([s],[s]) for s in MIX}
    plans.update({'same.'+s: ([s],[]) for s in MIX})
    measure('individual', plans, INDIVIDUAL)
    hashes = json.loads(Path('individual.json').read_text())['hashes']
    assert hashes == json.loads(Path('screen.json').read_text())['hashes']
    start = time.monotonic(), cpu()
    log = dict(utc=datetime.datetime.now(datetime.UTC).isoformat(), hashes=hashes,
               size=subprocess.check_output(['size','-A', *[p for p in hashes
                    if p.endswith('.so') or p in ('driver1','driver2')]], text=True))
    with open('whole.csv','w') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow('link batch mode pair order name sibling_ticks ns kib seeds sites_ns digests'.split())
        for link, batch in enumerate(BATCHES, 1):
            bench(writer, link, batch, meta['plans'])
    log.update(wall_s=time.monotonic()-start[0], cpu_s=cpu()-start[1])
    Path('whole.json').write_text(json.dumps(log, indent=2)+'\n')
