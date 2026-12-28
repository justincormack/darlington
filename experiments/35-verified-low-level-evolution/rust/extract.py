"""Trusted reader for precisely the pilot's acyclic, statically indexed MIR subset.

Translate both variants independently. Enumerate paths, accumulating the exact
ordered stores. Refuse any subsequent read through the frame or a reference
after a store. SSA names shadow previous names along individual paths.
"""
import re
import sys
from pathlib import Path


def require(cond, detail):
    if not cond:
        raise ValueError(detail)


def index(i, length, size):
    require(int(i) + 1 == int(length) <= size, (i, length, size))
    return int(i)


def operand(s):
    if m := re.fullmatch(r'(?:copy|move) _(\d+)', s):
        return 'v' + m[1]
    if m := re.fullmatch(r'const (\d+)_u64', s):
        require(int(m[1]) < 2**64, s)
        return '(' + m[1] + ' : Word)'
    raise ValueError(s)


def expression(fn, s, written):
    if m := re.fullmatch(r'copy (\(\*_1\)|_8)\[(\d+) of (\d+)\]', s):
        if m[1] == '_8':
            require(fn == 'sum35', s)
            return f'v8 {index(m[2], m[3], 4)}'
        require(not written, s)
        if fn == 'len35':
            return f'v1 {index(m[2], m[3], 4)}'
        return ['v1.a', 'v1.b', 'v1.cap', 'v1.x 0', 'v1.x 1', 'v1.x 2',
                'v1.y 0', 'v1.y 1', 'v1.y 2', 'v1.out 0', 'v1.out 1',
                'v1.out 2', 'v1.out 3'][index(m[2], m[3], 13)]
    if m := re.fullmatch(r'(AddWithOverflow|BitOr|Add|Gt|Ne)\(([^,]+), ([^,]+)\)', s):
        op = {'AddWithOverflow': 'overflow', 'BitOr': 'or64' if fn == 'len35' else 'Bool.or',
              'Add': 'HAdd.hAdd', 'Gt': 'gt64', 'Ne': 'ne64'}[m[1]]
        return f'{op} {operand(m[2])} {operand(m[3])}'
    if m := re.fullmatch(r'copy \(_(\d+)\.(0: u64|1: bool)\)', s):
        return 'v' + m[1] + ('.1' if m[2] == '0: u64' else '.2')
    if m := re.fullmatch(r'(.+) as u64 \(IntToInt\)', s):
        return 'cast64 ' + operand(m[1])
    if fn == 'add35' and s.startswith('[') and s.endswith(']'):
        fields = s[1:-1].split(', ')
        require(len(fields) == 4, s)
        return 'quad ' + ' '.join(map(operand, fields))
    if fn == 'sum35' and s in ('&(*_1)', '&_8'):
        require(not written, s)
        return 'v1' if s == '&(*_1)' else 'v8'
    return operand(s)


headers = {
    'add35': ('_1: &[u64; 13]) -> [u64; 4]', 'Frame', 'Quad'),
    'len35': ('_1: &[u64; 4]) -> u64', 'Quad', 'Word'),
    'sum35': ('_1: &mut [u64; 13]) -> u64', 'Frame', 'Word × Writes'),
}


def translate(fn, code):
    sig, arg, result = headers[fn]
    head, body = code.split('\n    bb0: {\n', 1)
    require(head.startswith(f'fn {fn}({sig} {{\n') and 'bb0:' not in head, head)
    blocks = {}
    for block in re.split(r'\n\n', '    bb0: {\n' + body):
        m = re.fullmatch(r'    (bb\d+): \{\n(.*)\n    \}', block, re.S)
        require(m and m[1] not in blocks, block)
        lines = [s.strip() for s in m[2].splitlines()]
        blocks[m[1]] = [s for s in lines if not re.fullmatch(r'Storage(Live|Dead)\(_\d+\);', s)]
    seen = set()
    print(f'def {fn} (v1 : {arg}) : {result} :=')

    def emit(bb, indent='  ', writes=(), stack=()):
        require(bb not in stack, bb)
        seen.add(bb)
        stack += (bb,)
        *prefix, term = blocks[bb]
        for stmt in prefix:
            if m := re.fullmatch(r'_(\d+) = (.+);', stmt):
                require(m[1] != '1', stmt)
                print(f'{indent}let v{m[1]} := {expression(fn, m[2], writes)}')
            elif m := re.fullmatch(r'\(\*_1\)\[(\d+) of (\d+)\] = (.+);', stmt):
                slot = index(m[1], m[2], 13)
                require(fn == 'sum35' and slot >= 9, stmt)
                name = f'store{len(writes)}'
                print(f'{indent}let {name} : Fin 4 × Word := ({slot - 9}, {operand(m[3])})')
                writes += (name,)
            else:
                raise ValueError(stmt)
        if term == 'return;':
            print(indent + ('(v0, [' + ', '.join(writes) + '])' if fn == 'sum35' else 'v0'))
        elif m := re.fullmatch(r'goto -> (bb\d+);', term):
            emit(m[1], indent, writes, stack)
        elif m := re.fullmatch(r'switchInt\((.+)\) -> \[0: (bb\d+), otherwise: (bb\d+)\];', term):
            require(fn in ('len35', 'sum35'), term)
            cond = operand(m[1]) + ('.val ≠ 0' if fn == 'len35' else ' = true')
            print(f'{indent}if {cond} then')
            emit(m[3], indent + '  ', writes, stack)
            print(indent + 'else')
            emit(m[2], indent + '  ', writes, stack)
        elif m := re.fullmatch(r'_(\d+) = (add35|len35)\((.+)\) -> \[return: (bb\d+), unwind unreachable\];', term):
            require(fn == 'sum35' and not writes and m[1] != '1', term)
            print(f'{indent}let v{m[1]} := {m[2]} {operand(m[3])}')
            emit(m[4], indent, writes, stack)
        else:
            raise ValueError(term)

    emit('bb0')
    require(seen == blocks.keys(), blocks.keys() - seen)
    print()


print('import RustOps\n\nopen Pilot Rust35\n')
for version in ('base', 'edited'):
    text = (Path(sys.argv[1]) / (version + '.mir')).read_text()
    funcs = re.findall(r'^fn (\w+)\(.*?\n\}', text, re.S | re.M)
    require(funcs == list(headers), funcs)
    print('namespace Rust35.' + version.capitalize() + '\n')
    for name in funcs:
        code = re.search(r'^fn ' + name + r'\(.*?\n\}', text, re.S | re.M)[0]
        translate(name, code[:-2])
    print('end Rust35.' + version.capitalize())
