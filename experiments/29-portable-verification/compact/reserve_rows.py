"""Post-selection test of the fixed E1 transfer on archived search tables.

This checks constants at addresses present in the disassembly. It makes no
claim about selection of a row or interpretation by the consuming code.
"""

import csv
import re
import subprocess
import tempfile
import time
from pathlib import Path

from bridge import generate
from fixed import ROOT, D, read, sha

S = ROOT.parent / "search/data"


def extract(g, width):
    # Search records GNU objdump output for both work and .rodata.
    mem = {}
    for line in g["const"].splitlines():
        match = re.match(r" ([0-9a-f]+) (.{35})", line)
        if match:
            start = int(match[1], 16)
            mem.update(enumerate(bytes.fromhex(match[2]), start))
    matches = set()
    for address in re.findall(r"lea\s+.*?\[rip.*?\]\s*# ([0-9a-f]+)", g["asm"]):
        base = int(address, 16)
        if all(base+i in mem for i in range(width*128)):
            matches.add((base, bytes(mem[base+i] for i in range(width*128))))
    # Require unambiguous table address. The independent Lean decision
    # checks every consumed lane of the selected constant.
    (table,) = [(a, b) for a, b in matches if all(
        (b[width*8*(1 << lane)] & 7) == 2*lane for lane in range(4))]
    return table


def run():
    archive = read(S / "reserve.json.gz")
    probe = read(S / "transfer.json.gz")["rows"]
    targets = {h: r["width"] for h, r in probe.items() if "width" in r}
    checks, seen, rows = {}, set(), []
    for z in archive["results"].values():
        for g in z["links"].values():
            h = g["binary"]
            if h not in targets or h in seen:
                continue
            seen.add(h)
            width = targets[h]
            addr, data = extract(g, width)
            key = 'r' + sha(data)
            checks[key] = dict(obj=dict(binary=h, base=addr, data=data.hex()),
                               cert=dict(base=addr, stores=[dict(width=width)]))
            rows.append([h, hex(addr), width, sha(data)])
    assert seen == targets.keys() and len(rows) == 46
    src = generate(checks)
    for key in sorted(checks):
        src += f"""
theorem witness_{key} (p : Word → Bool) (seen : List Word) (x y z w n : Nat)
    (h : seen.length + 4 ≤ n) (strict : Bool) :
    let kept := pack (rowWords linked_{key}) p x y z w
    Step p seen [x,y,z,w] kept (if strict then kept.length else 4) n :=
  transfer _ linked_{key}_valid p seen x y z w n h strict
#print axioms witness_{key}
"""
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'Reserve.lean'
        f.write_text(src)
        out = subprocess.check_output(["lean", "-j1", f], text=True)
    report = re.findall(r"depends on axioms: \[(.*?)\]", " ".join(out.split()))
    assert len(report) == 1 + 2*len(checks) and all(
        set(r.split(", ")) <= {"propext", "Quot.sound", "Classical.choice"}
        for r in report)
    print(len(rows), len(checks), sha(src), time.monotonic()-start)
    with (D / 'reserve_rows.csv').open('w') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(['linked_sha256', 'address', 'index_bytes', 'table_sha256'])
        writer.writerows(sorted(rows))


if __name__ == '__main__':
    run()
