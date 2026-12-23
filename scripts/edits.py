"""How does reusing the interpreter change Lake edit costs?"""
import csv
import random
import re

from build import OUT, ROOT, Release, output, sha, timed


def run():
    path = OUT/'Edits'
    path.mkdir(exist_ok=True)
    source = ROOT/'Benchmarks/Expression'
    whole = (source/'R.lean').read_text()
    derived = (source/'D.lean').read_text()
    interp, program = whole.split('def program')
    cached = path/'cached'
    (cached/'Candidate').mkdir(parents=True, exist_ok=True)
    (cached/'Candidate/Interpreter.lean').write_text(interp)
    sources = {'whole': whole, 'cached': 'import Candidate.Interpreter\n\ndef program' + program,
               'derived': derived}
    harness = (ROOT/'Main.lean').read_text()
    builds = {v: Release(path/v, src, harness) for v, src in sources.items()}
    obj = builds['cached'].ir/'Candidate/Interpreter.c.o.export'
    digest = sha(obj)
    rng = random.Random(4711)
    with (path/'edits.csv').open('w') as f:
        write = csv.writer(f, lineterminator='\n').writerow
        write(['round', 'literal', 'variant', 'wall_ns', 'cpu_ns', 'rss_kib',
               'candidate_ms', 'object_ms', 'main_ms', 'link_ms', 'result'])
        for i in range(14):
            expected = set()
            for v in rng.sample(list(builds), len(builds)):
                b = builds[v]
                needle = 'x + 7' if v == 'derived' else '.lit 7'
                assert sources[v].count(needle) == 1
                literal = 8+i
                new = sources[v].replace(needle, needle[:-1]+str(literal))
                (b.path/'Candidate.lean').write_text(new)
                log = b.path/f'edit{i}.log'
                log.write_text('')
                elapsed = timed(['lake', 'build'], b.path, log)
                trace = log.read_text()
                assert 'Built Candidate.Interpreter' not in trace and sha(obj) == digest
                phases = []
                for phase in ['Candidate', 'Candidate:c.o', 'Main', 'bench:exe']:
                    match = re.search('Built '+re.escape(phase)+r' (?:\(with exports\) )?\((\d+)ms\)', trace)
                    if not match:
                        raise RuntimeError(trace)
                    phases.append(int(match[1]))
                value = output(b.exe, '4096', '10', 'shared').split()[1]
                expected.add(value)
                write([i, literal, v, *elapsed, *phases, value])
            assert len(expected) == 1
            f.flush()


if __name__ == '__main__':
    run()
