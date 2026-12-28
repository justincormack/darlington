"""Mutate symbol bodies in relocatable objects, relink, re-extract and recheck."""
import io
import json
import subprocess
import traceback
from itertools import product
from hashlib import sha256
from pathlib import Path
from elftools.elf.elffile import ELFFile
from triton import SOLVER_STATE
from audit import extract, verify


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def edits(isa, arm, kind):
    rust = arm == 'rust'
    saved = kind == 'saved'
    if isa == 'amd64':
        if kind == 'carry':
            return [('4c1347', '4c0347')]
        if kind == 'branch':
            return [('7728', '7628')] if rust else [('773e', '763e')]
        if kind == 'store':
            return [('4c894608', '4c894610')]
        if rust:
            return [('31c9', '31db' if saved else '31d2'), ('0f95c1', '0f95c3' if saved else '0f95c2'),
                    ('480f44c1', '480f44c3' if saved else '480f44c2')]
        return [('b902000000', 'bb02000000' if saved else 'ba02000000'),
                ('480f45c1', '480f45c3' if saved else '480f45c2')]
    if kind == 'carry':
        return [('69010a9a', '69010a8b')] if rust else [('8400069a', '8400068b')]
    if kind == 'branch':
        return [('69000054', '68000054')] if rust else [('68020054', '69020054')]
    if kind == 'store':
        return [('282400a9', '28a400a9')] if rust else [('240400f9', '240800f9')]
    if rust:
        return [('48008052', '53008052' if saved else '51008052'),
                ('2001889a', '2001939a' if saved else '2001919a')]
    return [('450080d2', '530080d2' if saved else '510080d2'),
            ('a010809a', '6012809a' if saved else '2012809a')]


def patch(worker, out, name, changes):
    obj = worker.read_bytes()
    elf = ELFFile(io.BytesIO(obj))
    sym, = elf.get_section_by_name('.symtab').get_symbol_by_name(name)
    off = elf.get_section(sym['st_shndx'])['sh_offset'] + sym['st_value']
    end = off + sym['st_size']
    body = obj[off:end]
    for old, new in changes:
        a, b = bytes.fromhex(old), bytes.fromhex(new)
        assert body.count(a) == 1 and len(a) == len(b)
        body = body.replace(a, b)
    out.write_bytes(obj[:off] + body + obj[end:])


def trial(isa, arm, kind):
    base = Path('build')/isa
    cc = 'gcc' if isa == 'amd64' else 'aarch64-linux-gnu-gcc'
    worker, adapter = base/(arm+'.o'), base/'adapter.o'
    exe = base/arm
    out = base/'faults'
    out.mkdir(exist_ok=True)
    link = out/f'{arm}-{kind}'
    obj = link.with_suffix('.o')
    if kind == 'target':
        name = 'client'
        subprocess.run([cc, '-Dpoly=vmul', '-O3', '-c',
                        '../../35-verified-low-level-evolution/library/bench/adapter.c',
                        '-o', obj], check=True)
        adapter = obj
    else:
        name = 'vlen' if kind in ('saved', 'scratch') else 'add_into'
        patch(worker, obj, name, edits(isa, arm, kind))
        worker = obj
    subprocess.run([cc, '-no-pie', base/'harness.o', adapter, worker, '-o', link], check=True)
    baseline = extract(exe.read_bytes(), isa)
    blob = link.read_bytes()
    syms = extract(blob, isa)
    assert [n for n in syms if syms[n] != baseline[n]] == [name]
    row = dict(isa=isa, arm=arm, fault=kind, name=name, object_sha256=digest(obj),
               parent_sha256=digest(exe), exe_sha256=digest(link), pc=hex(syms[name][0]),
               old=baseline[name][1].hex(), new=syms[name][1].hex())
    try:
        verify(blob, isa, syms, name)
    except (AssertionError, ValueError) as e:
        row['trace'] = traceback.format_exc()
        if kind in ('carry', 'branch', 'saved'):
            assert isinstance(e, ValueError)
            assert e.args[0][0 if isa == 'amd64' else 2] == SOLVER_STATE.SAT
            row['reason'] = 'SAT'
        elif kind == 'store':
            assert isinstance(e, AssertionError)
            assert ('S-256' if isa == 'amd64' else 'bounds') in row['trace']
            row['reason'] = 'bounds'
        elif kind == 'target':
            assert isinstance(e, AssertionError)
            assert ('v.evaluate()' if isa == 'amd64' else 'call target') in row['trace']
            row['reason'] = 'direct target'
        else:
            raise
        row['verdict'] = 'rejected'
    else:
        assert kind == 'scratch', ('false acceptance', row)
        row['verdict'] = 'accepted'
    print(json.dumps(row), flush=True)


if __name__ == '__main__':
    for args in product(('amd64', 'arm64'), ('rust', 'asm'),
                        ('carry', 'branch', 'store', 'target', 'saved', 'scratch')):
        trial(*args)
