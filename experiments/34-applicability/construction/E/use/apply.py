import sys
import json
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from solution import Rewrites

def solve(name):
    source = here.parents[2] / 'corpus' / (name + '.json')
    edits = Rewrites(name, json.loads(source.read_text()))
    if name == 'east':
        edits.full_pack('alder', 'c')
        edits.current_update('alder', 'e')
        edits.full_pack('larch', 'd')
        edits.current_update('fir', 'd')
    elif name == 'north':
        edits.full_pack('batch', 'first')
        edits.full_pack('batch', 'second')
        edits.current_update('rollup', 'current')
    elif name == 'west':
        edits.full_pack('blue', 'd')
        edits.current_update('green', 't')
        edits.full_pack('gold', 't')
    assert not edits.skipped, edits.skipped
    return edits.changes

if __name__ == '__main__':
    changes = {}
    for name in ('east', 'north', 'south', 'west'):
        changes.update(solve(name))
    print(json.dumps(changes, indent=2))
