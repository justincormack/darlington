"""Compile every pilot executable separately with the same toolchain."""
import concurrent.futures
import re
import shutil
import time

from common import ROOT, TASKS, TOOLCHAIN, WORK, digest, prepare, run, save
from generate import space


def compile_one(job):
    task, name, src = job
    base = WORK / task
    d = base / name
    d.mkdir(exist_ok=True)
    for f in ['Spec.lean','Spec.olean','Spec.c','Main.lean']:
        shutil.copyfile(base / f, d / f)
    (d / 'Solution.lean').write_text(src)
    times = {}
    for label, args in [
        ('elaborate', ['lean', '-j2', '-o', 'Solution.olean', '-c', 'Solution.c', 'Solution.lean']),
        ('harness', ['lean', '-j2', '-c', 'Main.c', 'Main.lean']),
        ('native', ['leanc', '-O3', 'Spec.c', 'Solution.c', 'Main.c', '-o', 'bench'])]:
        times[label] = run(d, args)[1]
    c = (d / 'Main.c').read_text()
    assert re.search(r'= lean_io_mono_nanos_now\(\);\s*\w+ = l_target\(.*?\);[^{}]*?= lean_io_mono_nanos_now\(\);', c), name
    files = {f: digest((d / f).read_bytes()) for f in
             ['Spec.lean', 'Solution.lean', 'Main.lean', 'Spec.c', 'Solution.c', 'Main.c', 'bench']}
    text = int(run(d, ['size', 'bench'])[0].stdout.splitlines()[1].split()[0])
    return dict(task=task, name=name, files=files, text=text, seconds=times)


if __name__ == '__main__':
    started = time.monotonic()
    setup = {}
    for task in TASKS:
        base = WORK / task
        setup[task] = prepare(base, task)
        shutil.copyfile(ROOT / task / 'Main.lean', base / 'Main.lean')
    jobs = [(task, name, src) for task in TASKS for name, src in space(task)]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(compile_one, jobs))
    save('builds.json', dict(setup=setup, builds=rows, toolchain=TOOLCHAIN,
                             wall=time.monotonic()-started))
    print(len(rows), 'executables')
