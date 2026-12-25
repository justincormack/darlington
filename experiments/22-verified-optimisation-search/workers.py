"""Fingerprint linked functions defined by the pilot's Solution module on x86-64."""
import json
import re

from common import DATA, WORK, digest, run, save


def identify(folder, files):
    binary = folder / 'bench'
    src = (folder / 'Solution.c').read_text()
    assert digest(binary.read_bytes()) == files['bench']
    assert digest(src) == files['Solution.c']
    names = set(re.findall(r'^(?:LEAN_EXPORT |static )[^\n(]*?\b(l_\w+)\([^\n]*\)\s*\{', src, re.M))
    lines = run(folder, ['nm', '-S', '--defined-only', 'bench'])[0].stdout.splitlines()
    symbols = {}
    for line in lines:
        parts = line.split()
        if len(parts) == 4 and parts[2].lower() == 't' and parts[3] in names:
            symbols[parts[3]] = (int(parts[0],16), int(parts[1],16))
    assert 'l_target' in symbols, folder
    lo = min(v for v,_ in symbols.values())
    hi = max(v+n for v,n in symbols.values())
    dump = run(folder, ['objdump', '-d', '--no-show-raw-insn', '-Mintel',
                        f'--start-address={lo}', f'--stop-address={hi}', 'bench'])[0].stdout
    lines = []
    for s in dump.splitlines():
        m = re.match(r'\s*([0-9a-f]+):\s+(.+)', s)
        if m:
            lines.append((int(m[1],16), m[2]))
    records = {}
    for name, (start, size) in sorted(symbols.items()):
        body = []
        for pc, asm in lines:
            if start <= pc < start+size:
                asm = re.sub(r'\b[0-9a-f]+ (?=<)', '', asm)
                asm = re.sub(r'\[rip[+-]0x[0-9a-f]+\]', '[rip]', asm)
                body.append(' '.join(asm.split()))
        assert body, name
        records[name] = dict(start=start, size=size, instructions=len(body), hash=digest('\n'.join(body)))
    return dict(symbols=records, bytes=sum(s['size'] for s in records.values()),
                worker=digest(json.dumps({k:v['hash'] for k,v in records.items()}, sort_keys=True)))


if __name__ == '__main__':
    builds = json.loads((DATA/'builds.json').read_text())['builds']
    save('workers.json', {b['task']+'/'+b['name']:identify(WORK/b['task']/b['name'], b['files']) for b in builds})
