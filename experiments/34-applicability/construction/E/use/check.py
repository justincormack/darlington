"""Regression check for the ten requests and all remaining primitive sites."""
from apply import Rewrites, here, solve
import json

expected = {
    'east': {
        'alder.c': ['pack', 0, ['alder.b', 'maple.w', 'maple.y']],
        'alder.e': ['update', 0, ['alder.d', 'pine.r', 'pine.q']],
        'fir.d': ['update', 0, ['fir.c', 'fir.b', 'pine.r', 'pine.q']],
        'larch.d': ['pack', 2, ['larch.c', 'larch.a', 'maple.w', 'maple.y']],
    },
    'north': {
        'batch.first': ['pack', 0, ['batch.target', 'page.result', 'page.body', 'page.block']],
        'batch.second': ['pack', 2, ['batch.area', 'batch.reserve']],
        'rollup.current': ['update', 0, ['rollup.positions', 'column.result', 'column.indices']],
    },
    'south': {},
    'west': {
        'blue.d': ['pack', 0, ['blue.c']],
        'green.t': ['update', 0, ['green.s']],
        'gold.t': ['pack', 2, ['gold.s', 'gold.b']],
    },
}
for name, mapping in expected.items():
    assert solve(name) == {name + '.' + site: v for site, v in mapping.items()}
    source = here.parents[2] / 'corpus' / (name + '.json')
    module = json.loads(source.read_text())
    guard = Rewrites(name, module)
    for fn, statements in module.items():
        for local, op, *_ in statements:
            if op in ('call', 'pack', 'update', 'count', 'hash') and fn+'.'+local not in mapping:
                assert not guard.full_pack(fn, local)
                assert not guard.current_update(fn, local)
    print(name, len(mapping), len(guard.skipped))
