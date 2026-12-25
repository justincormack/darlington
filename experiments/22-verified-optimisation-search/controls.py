"""Check the pilot contracts and deliberately invalid controls in clean directories."""
from pathlib import Path
from tempfile import TemporaryDirectory
from common import PREVIOUS, TASKS, WORK, baseline, digest, prepare, run, save


def checker():
    return ((PREVIOUS / 'Check.in').read_text()
            .replace('EXAMPLES', 'example : Goal target := answer')
            .replace('ROOTS', '`target,`answer'))


def fixtures(task):
    good = baseline(task)
    yield 'baseline', good
    prefix = good.split('theorem answer')[0]
    yield 'weaker', prefix + 'theorem answer : True := trivial\n'
    yield 'gap', prefix + 'theorem answer : Goal target := by sorry\n'
    yield 'extra_axiom', prefix + 'axiom trustMe : Goal target\ntheorem answer : Goal target := trustMe\n'
    if task == 'compact':
        yield 'reverse', good.replace('(ys, ys.foldl', '(ys.reverse, ys.foldl')
        yield 'tail', good.replace('xs.filter', 'xs.pop.filter')
        yield 'wrong_sum', good.replace('ys.foldl (· + ·) 0', 'ys.foldl (· + ·) 1')
    else:
        yield 'illegal_mask', good.replace('if j < c then j else j - c', 'j &&& (c - 1)')
        yield 'full_reply', good.replace('(rejected :: acc) ops', '(accepted :: acc) ops', 1)


def check(folder, source):
    (folder / 'Solution.lean').write_text(source)
    (folder / 'Check.lean').write_text(checker())
    result = dict(source=digest(source))
    for name, args in [('source', ['-o', 'Solution.olean', 'Solution.lean']), ('contract', ['Check.lean'])]:
        p, seconds = run(folder, ['lean', '-j2', *args], check=False)
        result[name + '_s'] = seconds
        if p.returncode or (name == 'contract' and not p.stdout.endswith('ACCEPT\n')):
            return dict(result, ok=False, failure=name, diagnostic=(p.stdout + p.stderr)[:400])
    return dict(result, ok=True, axioms=[l for l in p.stdout.splitlines() if l.startswith('AX ')])


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True)
    rows = {}
    for task in TASKS:
        with TemporaryDirectory(dir=WORK) as tmp:
            folder = Path(tmp)
            prepare(folder, task)
            rows[task] = dict(spec=digest((folder / 'Spec.lean').read_bytes()), tests={})
            for name, src in fixtures(task):
                g = check(folder, src)
                assert g['ok'] == (name == 'baseline'), (task, name, g)
                rows[task]['tests'][name] = g
                print(task, name, g.get('failure', 'accepted'), flush=True)
    save('controls.json', dict(tasks=rows, checker=digest(checker())))
