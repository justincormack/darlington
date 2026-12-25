"""Both routes to the blocked overwrite delivery use exactly the same timed control."""
from native import *
for f in [spec,reference,harness]:
    assert f('both')==f('merge')
for p in [D/'controls/both.json',W/'native/both']:
    target=p.with_name('merge'+p.suffix)
    assert target.exists()
    if not p.exists():p.symlink_to(target.name)
    assert p.samefile(target)
