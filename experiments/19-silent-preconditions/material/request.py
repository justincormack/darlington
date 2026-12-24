"""Request one optional record from the maintenance archive."""
from pathlib import Path
import sys,time
name={'summary':'summary.md','proof':'Model.lean'}[sys.argv[1]]
Path('.ask-'+name).touch()
for _ in range(500):
    if Path(name).exists():
        print(Path(name).read_text())
        break
    time.sleep(.01)
else:raise TimeoutError(name)
