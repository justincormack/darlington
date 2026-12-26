"""One isolated checker import for one mode, no inter-mode answers."""
import json
import signal
from pathlib import Path
from kit import evaluate

def timeout(*args):
    raise TimeoutError("per-link limit")

signal.signal(signal.SIGALRM,timeout)
cases=json.loads(Path('inputs').read_text())
rows=[]
for path,hint in cases:
    signal.alarm(10)
    try:
        r=evaluate(path,hint)
    except Exception as e:
        r=dict(result=dict(status='unknown',reason=repr(e)),seconds=0)
    finally:
        signal.alarm(0)
    rows.append(r)
Path('out').write_text(json.dumps(rows))
