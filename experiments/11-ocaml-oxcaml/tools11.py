"""Private builds. All scripts run from the experiment directory."""
from pathlib import Path
import csv
import hashlib
import os
import subprocess as sp

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]/'.lake/ocaml11'
WORK.mkdir(parents=True, exist_ok=True)
DATA = HERE/'data'
SWITCH = {'A': '5.4.0', 'B': '5.4.0+ox'}
CPU = int(os.getenv('BENCH_CPU', '4'))


def run(cmd, cwd=HERE, stdin=None, check=True):
    p = sp.run(cmd, cwd=cwd, text=True, errors='backslashreplace', input=stdin, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f'{cmd} in {cwd}\n{p.stderr[-3000:]}\n{p.stdout[-400:]}')
    return p


def compiler(arm):
    if arm == 'dev':
        return ['/usr/bin/ocamlopt']
    return ['opam','exec','--switch='+SWITCH[arm],'--','ocamlopt']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, fields, rows):
    with (DATA/(name+'.csv')).open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
