"""Freeze target IDs from the screen only. Short pack runs no vector body."""
from evaluate import MIX, TRUTH, Path, json

screen = json.loads(Path('screen.json').read_text())
ids = [s for s in MIX if screen['summary'][s][2] == 'win' and
       TRUTH[s][:2] != ['pack', 1]]
Path('targets.json').write_text(json.dumps(ids, indent=2)+'\n')
