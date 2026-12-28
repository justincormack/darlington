"""Compare fresh build, test, checked path and fault identities with the recorded run."""
import json
import re
from pathlib import Path
from collections import defaultdict

if not __debug__:
    raise RuntimeError("assertions required")


def read(folder, name):
    return (Path(folder)/name).read_text()


def identities(folder):
    recorded = re.findall(r'^([0-9a-f]{64})  (.*)$', read(folder, 'build.txt'), re.M)
    return sorted(recorded)


def paths(folder):
    records = []
    for r in map(json.loads, read(folder, 'checks.jsonl').splitlines()):
        assert r['verdict'] == 'pass'
        records.append((r['exe'], r['sha256'], r['symbol'], r['address'], r['body'],
                        {k: sorted(v) for k, v in r['paths'].items()}))
    assert len(records) == 36
    return records


def faults(folder):
    records = []
    for r in map(json.loads, read(folder, 'faults.jsonl').splitlines()):
        r.pop('trace', None)
        records.append(r)
    assert len(records) == 24
    return records


for project in (identities, paths, faults):
    assert project('raw') == project('build/raw'), project.__name__
for report in ('tests.txt', 'decode.txt'):
    assert read('raw', report) == read('build/raw', report), report
print('Recorded build identities, tests, decode, 36 machine verdicts and 24 controls matched')
costs = defaultdict(lambda: [0, 0])
for row in map(json.loads, read('build/raw', 'checks.jsonl').splitlines()):
    costs[row['exe']][0] += row['wall_s']
    costs[row['exe']][1] += row['cpu_s']
for exe, (wall, cpu) in costs.items():
    print(f'{exe} machine checks {wall:.3f} wall {cpu:.3f} CPU')
