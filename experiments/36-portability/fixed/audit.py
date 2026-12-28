"""Bind T and machine checks to the same ELF files and emit per-entry evidence."""
import io
import json
import sys
import time
import traceback
from hashlib import sha256
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection
import armcheck
sys.path.insert(0, '../../35-verified-low-level-evolution/library')
import check as amdcheck

NAMES = 'add_into vlen vcmp vadd vsub vmul vmadd poly client'.split()


def extract(blob, isa):
    elf = ELFFile(io.BytesIO(blob))
    assert elf.little_endian and elf.elfclass == 64 and elf.header.e_type == 'ET_EXEC'
    assert elf.header.e_machine == {'arm64': 'EM_AARCH64', 'amd64': 'EM_X86_64'}[isa]
    symbols = {}
    ranges = []
    for name in NAMES:
        sym, = elf.get_section_by_name('.symtab').get_symbol_by_name(name)
        assert sym['st_info']['type'] == 'STT_FUNC' and sym['st_size'] > 0
        start, n = sym['st_value'], sym['st_size']
        offset, = elf.address_offsets(start, n)
        assert any(seg['p_type'] == 'PT_LOAD' and (seg['p_flags'] & 3) == 1
                   and seg['p_vaddr'] <= start and start+n <= seg['p_vaddr']+seg['p_filesz']
                   and seg['p_offset']+start-seg['p_vaddr'] == offset for seg in elf.iter_segments())
        assert all(start+n <= lo or start >= hi for lo, hi in ranges)
        ranges.append((start, start+n))
        symbols[name] = (start, blob[offset:offset+n])
        if isa == 'amd64':
            assert symbols[name] == amdcheck.extract(blob, name)
    for sec in elf.iter_sections():
        if isinstance(sec, RelocationSection):
            for rel in sec.iter_relocations():
                assert not any(lo-15 <= rel['r_offset'] < hi for lo, hi in ranges)
    return symbols


def verify(blob, isa, symbols, name):
    result = {}
    for alias in ([False, True] if name == 'add_into' else [False]):
        mode = 'inplace' if alias else 'default'
        if isa == 'arm64':
            result[mode] = armcheck.verify(symbols, name, alias)
        else:
            result[mode] = amdcheck.verify(blob, name, alias=alias)
    return result


def audit(exe):
    isa = exe.parent.name
    blob = exe.read_bytes()
    symbols = extract(blob, isa)
    failed = set()
    for name, (start, body) in symbols.items():
        row = dict(exe=str(exe), sha256=sha256(blob).hexdigest(), symbol=name,
                   address=hex(start), size=len(body), body=body.hex(), body_sha256=sha256(body).hexdigest())
        t = time.monotonic()
        cpu = time.process_time()
        try:
            if name == 'client':
                assert 'poly' not in failed, 'unverified callee'
                row['callee'] = hex(symbols['poly'][0])
                row['poly_sha256'] = sha256(symbols['poly'][1]).hexdigest()
            row['paths'] = verify(blob, isa, symbols, name)
            row['verdict'] = 'pass'
        except Exception:
            row['verdict'] = 'open'
            row['trace'] = traceback.format_exc()
            failed.add(name)
        row['wall_s'] = round(time.monotonic()-t, 6)
        row['cpu_s'] = round(time.process_time()-cpu, 6)
        print(json.dumps(row), flush=True)
    return failed


if __name__ == '__main__':
    results = [audit(Path(file)) for file in sys.argv[1:]]
    sys.exit(int(any(results)))
