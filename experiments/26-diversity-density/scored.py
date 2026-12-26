"""Tools for frozen evaluator builds. The changed distributions never enter a packet."""

from live import *
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from linked import graph
import tune


def personal(t, b):
    return f"{t}-{b}"


def code_id(t, src):
    return t + "-" + sha(src)[:20]


def directory(t, src, opt):
    return WORK / "built" / (code_id(t, src) + f"-{opt}")


def setup(d, t):
    d.mkdir(exist_ok=True, parents=True)
    harness(d, t)
    s = (d / "bench.rs").read_text()
    for a, b in [
        ("65536, 1, 128, 4096", "97, 1, 13, 262144"),
        ("1024, 32, 2048, 262144", "65537, 16, 2049, 2048"),
        ("262147, 16381", "524291, 4099"),
        ("0xfc000000, 0", "0xfff00000, 0"),
        ("5 => (a % 8)", "5 => (a % 2)"),
    ]:
        assert a in s
        s = s.replace(a, b)
    (d / "bench.rs").write_text(s)


def compile_one(t, src, opt, cpu, probe=False, d=None, pad=0):
    if d is None:
        d = directory(t, src, opt)
    setup(d, t)
    (d / "candidate.rs").write_text(src)
    record = lab.build(d, opt, cpu, probe, pad)
    if not probe:
        _, record["check"] = lab.execute(d, ["./bench"], cpu)
        record["text"] = int(
            sp.check_output(["size", d / "bench"], text=True).splitlines()[1].split()[0]
        )
        record["graph"] = graph(d)
    return d, record


def elapsed(build):
    return sum(build[k]["wall"] for k in ["cc", "ld", "check"] if k in build)


def train_one(job, cpu):
    t, src, opt, seeds, screen = job
    key = code_id(t, src) + f"-{opt}"
    path = DATA / "builds" / (key + ".json.gz")
    if path.exists():
        row = read(path)
        if all(str(i) in row.get("runs", {}) for i in seeds) and (
            not screen or "fast" in row
        ):
            return
    else:
        row = dict(task=t, opt=opt, src=src, cpu=cpu, runs={})
    try:
        d, b = compile_one(t, src, opt, cpu)
        if "build" in row:
            assert row["build"]["binary"] == b["binary"]
        row["build"] = b
        if screen:
            row["fast"] = lab.run(d, cpu, 47, 1, range(6))
            row["long"] = lab.run(d, cpu, 47, 5, range(6))
            row["repeat"] = lab.build(d, opt, cpu)
            assert b["binary"] == row["repeat"]["binary"]
        for seed in seeds:
            if str(seed) not in row["runs"]:
                row["runs"][str(seed)] = lab.run(d, cpu, seed, 3)
    except (ValueError, sp.TimeoutExpired) as e:
        row["error"] = str(e)
        print("failed", key, str(e)[-180:], flush=True)
    write(path, row)


def work(items, fn, cores=range(4)):
    def part(c):
        return items[c :: len(cores)]

    from multiprocessing import Process

    procs = [
        Process(target=serial, args=(part(k), fn, cpu)) for k, cpu in enumerate(cores)
    ]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    assert all(p.exitcode == 0 for p in procs)


def serial(items, fn, cpu):
    os.sched_setaffinity(0, {cpu})
    for x in items:
        fn(x, cpu)


@lru_cache(None)
def training(t, src, opt=3):
    return read(DATA / "builds" / (code_id(t, src) + f"-{opt}.json.gz"))


def train_score(t, src, seed):
    r = training(t, src)
    if "error" in r:
        return math.inf
    return lab.score(r["runs"][str(seed)])


def corpus(t):
    return [(a, f, seed_src(t, f, a)) for a in [0, 1] for f in FAMILIES[t]]


def configurations(s):
    return [("base", s), *tune.variants(s)]


def matrix():
    todo = {}

    def add(t, s, opt, seed=None, screen=False):
        row = todo.setdefault((t, s, opt), [t, s, opt, [], False])
        if seed is not None and seed not in row[3]:
            row[3].append(seed)
        row[4] |= screen

    for t in TASKS:
        for a, f, src in corpus(t):
            for opt in range(4):
                add(t, src, opt, screen=True)
            for _, s in configurations(src):
                add(t, s, 3, 37)
                if a == 0 and f == BASE[t]:
                    for b in range(1, 4):
                        add(t, s, 3, 101 + b)
    out = list(todo.values())
    random.Random(2602).shuffle(out)
    return out


if __name__ == "__main__":
    jobs0 = matrix()
    print(len(jobs0), "compiler jobs", flush=True)
    work(jobs0, train_one)
