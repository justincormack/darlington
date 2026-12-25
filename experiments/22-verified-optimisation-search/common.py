"""Shared paths, build accounting and two fixed baselines."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time
import gzip

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / '21-verified-development'
DATA = ROOT / 'data'
WORK = Path(os.environ.get('W', ROOT.parents[1] / '.lake/lean22')).resolve()
TOOLCHAIN = (ROOT.parents[1] / 'lean-toolchain').read_text().strip()
TASKS = ('compact', 'fifo')


def digest(data):
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()


def save(name, data):
    (DATA / name).write_text(json.dumps(data, indent=1, sort_keys=True) + '\n')


def run(folder, args, check=True):
    start = time.monotonic()
    p = subprocess.run(args, cwd=folder, env=dict(os.environ, ELAN_TOOLCHAIN=TOOLCHAIN, LEAN_PATH='.'),
                       capture_output=True, text=True, timeout=90)
    duration = time.monotonic() - start
    if check and p.returncode:
        raise RuntimeError((folder, args, p.stdout[-1200:], p.stderr[-500:]))
    return p, duration


def baseline(task):
    if task == 'compact':
        return (ROOT / 'compact/Baseline.lean').read_text()
    assert task == 'fifo'
    d = PREVIOUS / 'data/runs/1Aflat'
    body = json.loads(gzip.decompress((d / 'session.json.gz').read_bytes()))['drafts'][4][1]
    assert digest(body) == json.loads((d / 'build5.json').read_text())['files']['Solution.lean']
    assert (ROOT / 'fifo/Spec.lean').read_bytes() == (PREVIOUS / 'tickets/Old.lean').read_bytes()
    return body


def prepare(folder, task):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'Spec.lean').write_bytes((ROOT / task / 'Spec.lean').read_bytes())
    return run(folder, ['lean', '-j2', '-o', 'Spec.olean', '-c', 'Spec.c', 'Spec.lean'])[1]
