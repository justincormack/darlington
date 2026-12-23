"""Reproduce Lake's native build with one replaceable candidate object."""
import hashlib
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '.lake' / 'experiment'
BIN = Path(subprocess.check_output(['lean', '--print-prefix'], text=True).strip()) / 'bin'
CLANG = BIN / 'clang'
LEAN = BIN / 'lean'
CPU = int(os.environ.get('BENCH_CPU', sorted(os.sched_getaffinity(0))[len(os.sched_getaffinity(0))//4]))
os.sched_setaffinity(0, {CPU})


def output(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True, stderr=subprocess.STDOUT)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timed(cmd, cwd, log):
    with log.open('a') as f:
        print('$', shlex.join(map(str, cmd)), file=f, flush=True)
        start = time.perf_counter_ns()
        with subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=f) as p:
            _, status, ru = os.wait4(p.pid, 0)
            elapsed = time.perf_counter_ns() - start
            p.returncode = os.waitstatus_to_exitcode(status)
            if p.returncode:
                raise RuntimeError(log.read_text()[-2000:])
    return elapsed, round((ru.ru_utime + ru.ru_stime) * 1e9), ru.ru_maxrss


def project(path, source, harness):
    path.mkdir(parents=True, exist_ok=True)
    for name in ('lean-toolchain', 'lakefile.toml', 'lake-manifest.json'):
        shutil.copy(ROOT / name, path)
    (path / 'Candidate.lean').write_text(source)
    (path / 'Main.lean').write_text(harness)


class Release:
    def __init__(self, path, source, harness):
        self.path = path
        project(path, source, harness)
        if (path/'.lake/build').exists():
            shutil.rmtree(path/'.lake/build')
        self.log = path / 'lake.log'
        self.log.write_text('')
        self.time = timed(['lake', '-v', 'build'], path, self.log)
        build = path / '.lake/build'
        self.ir = build / 'ir'
        self.exe = build / 'bin/bench'
        self.main = self.ir / 'Main.c.o.export'
        self.setup = self.ir / 'Candidate.setup.json'
        line, = [s for s in self.log.read_text().splitlines() if '/clang -c' in s and 'Candidate.c ' in s]
        args = shlex.split(line.split('Candidate.c ', 1)[1])
        assert [a for a in args if a.startswith('-O')] == ['-O3']
        self.flags = [a for a in args if a != '-O3']
        rsp = shlex.split(self.exe.with_suffix('.rsp').read_text())
        candidate = str(self.ir / 'Candidate.c.o.export')
        assert rsp[0] == str(self.main) and rsp.count(candidate) == 1
        self.libs = [arg for arg in rsp[1:] if arg != candidate]
        assert not any('lto' in a.lower() for a in args + self.libs)
        c = (self.ir / 'Main.c').read_text()
        assert re.search(r'= lean_io_mono_nanos_now\(\);\s+\w+ = darlington_kernel\(\w+\);\s+\w+ = lean_io_mono_nanos_now\(\);', c)

    def emit(self, dest):
        return [LEAN, 'Candidate.lean', '-o', dest/'Candidate.olean', '-i', dest/'Candidate.ilean',
                '-c', dest/'Candidate.c', '--setup', self.setup, '--json']

    def compile(self, c, level, obj):
        return [CLANG, '-c', '-o', obj, c, *self.flags, '-O'+level, '-fno-lto']

    def link(self, obj, exe):
        return [CLANG, '-o', exe, self.main, obj, *self.libs, '-fno-lto']


def machine():
    commands = [['uname', '-srvmo'], ['cat', '/etc/os-release'], ['lscpu'], ['lean', '--version'],
                ['lake', '--version'], [CLANG, '--version'], [BIN/'ld.lld', '--version'],
                ['python3', '--version'], ['objdump', '--version']]
    return f'CPU affinity {CPU}\n' + ''.join(output(*cmd) for cmd in commands)


def smoke():
    path = OUT / 'smoke'
    release = Release(path/'release', (ROOT/'Candidate.lean').read_text(), (ROOT/'Main.lean').read_text())
    log = path/'commands.log'
    log.write_text('')
    c = path/'Candidate.c'
    print(machine())
    print('Lake command log and link inputs')
    print(release.log.read_text(), release.exe.with_suffix('.rsp').read_text())
    print('Timings in ns wall, ns CPU, KiB peak RSS')
    print('Lake', release.time)
    print('Lean', timed(release.emit(path), release.path, log))
    assert sha(c) == sha(release.ir/'Candidate.c')
    digest = sha(c)
    print('SHA256', digest)
    trace = output(LEAN, '-Dtrace.compiler.ir.result=true', 'Candidate.lean', cwd=release.path)
    assert 'def kernel ' in trace
    (path/'Candidate.ir').write_text(trace)
    args = ['256', '20', 'shared']
    expected = output(release.exe, *args).split()[1:]
    for level in '13':
        obj, exe = path/('O'+level+'.o'), path/('O'+level)
        compile_cmd = release.compile(c, level, obj)
        link_cmd = release.link(obj, exe)
        assert sha(c) == digest
        print('O'+level, 'compile', timed(compile_cmd, path, log))
        for cmd in (compile_cmd, link_cmd):
            verbose = output(*cmd, '-###')
            (exe.with_suffix('.compile' if cmd == compile_cmd else '.link')).write_text(verbose)
            assert '-flto' not in verbose
        print('O'+level, 'link', timed(link_cmd, path, log))
        (exe.with_suffix('.asm')).write_text(output('objdump', '-dr', obj))
        assert 'darlington_kernel' in output('objdump', '-dr', release.main)
        result = output(exe, *args)
        print('O'+level, 'ns, result, original', result.strip())
        assert result.split()[1:] == expected == ['12757238777857', '49033166319']
    print(log.read_text(), end="")


if __name__ == '__main__':
    smoke()
