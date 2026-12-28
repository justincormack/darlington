"""Translate the single-block carry fixture's executable MIR with a closed grammar."""
import re
import sys
from pathlib import Path

head, sep, body = Path(sys.argv[1]).read_text().partition('    bb0: {\n')
assert 'fn adc(_1: u64, _2: u64, _3: bool) -> (u64, bool) {' in head
assert body.endswith('        return;\n    }\n}\n')
print("""import Std
namespace Smoke35
def addOverflow (a b : BitVec 64) : BitVec 64 × Bool :=
  (a + b, decide (a.toNat + b.toNat ≥ 2^64))
def adc (v1 v2 : BitVec 64) (v3 : Bool) : BitVec 64 × Bool :=""")
for stmt in body.split('        return;')[0].splitlines():
    stmt = stmt.strip()
    if re.fullmatch(r'Storage(Live|Dead)\(_\d+\);', stmt):
        continue
    lhs, rhs = re.fullmatch(r'_(\d+) = (.+);', stmt).groups()
    for pat, template in [
            (r'AddWithOverflow\(copy _(\d+), copy _(\d+)\)', r'addOverflow v\1 v\2'),
            (r'BitOr\(copy _(\d+), copy _(\d+)\)', r'v\1 || v\2'),
            (r'copy \(_(\d+)\.0: u64\)', r'v\1.1'),
            (r'copy \(_(\d+)\.1: bool\)', r'v\1.2'),
            (r'copy _(\d+) as u64 \(IntToInt\)', r'if v\1 then 1#64 else 0#64'),
            (r'\(copy _(\d+), move _(\d+)\)', r'(v\1, v\2)')]:
        m = re.fullmatch(pat, rhs)
        if m:
            print(f'  let v{lhs} := {m.expand(template)}')
            break
    else:
        raise ValueError(stmt)
print('  v0\n')
print(Path(__file__).with_name('CarryProof.lean.in').read_text(), end='')
