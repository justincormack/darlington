import time
start = time.process_time()
import json
from pathlib import Path
from library import apply

folder = Path(__file__).parent
candidates = set(json.loads((folder/'initial.json').read_text()))
candidates.add('west.green.t') # id forwards kernel update
chosen = {}
def select(site, primitive, profile, path=None):
    assert site in candidates
    witness = apply(site, primitive, profile, path.split() if path else None)
    print(site, witness)
    assert witness
    chosen[site] = witness

select('east.alder.c', 'pack', 0)
select('east.alder.e', 'update', 0)
select('east.larch.d', 'pack', 2, 'larch.c larch.a maple.w maple.y')
select('east.fir.d', 'update', 0, 'fir.c fir.b pine.r pine.q')
select('north.batch.first', 'pack', 0, 'batch.target page.result page.body page.block')
select('north.batch.second', 'pack', 2)
select('north.rollup.current', 'update', 0)
select('west.blue.d', 'pack', 0)
select('west.gold.t', 'pack', 2, 'gold.s gold.b')
select('west.green.t', 'update', 0)
print(sorted(candidates - chosen.keys()))
with (folder/'final.json').open('x') as f:
    json.dump(chosen, f, indent=2)
    f.write('\n')
print('CPU seconds', time.process_time()-start)
