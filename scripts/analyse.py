"""Regenerate tables from a retained run, without a Lean installation."""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parents[1] / 'experiments/01-source-to-c'
SCOPES = ('c', 'candidate', 'clean')


def table(file, rows):
    with file.open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def summary(key, series):
    q = quantiles(series, n=4, method='inclusive')
    return {key: round(median(series), 4), key+'_iqr': round(q[2] - q[0], 4)}


def ratio(xs, ys):
    # Order statistic interval for a population median. Keep whole rounds paired.
    rs = sorted(x/y for x, y in zip(xs, ys, strict=True))
    assert len(rs) in (5, 9)
    trim = 1 if len(rs) == 9 else 0
    return median(rs), rs[trim], rs[-1-trim]


def interval(prefix, values):
    return {prefix+k: round(x, 5) for k, x in zip(('', '_lo', '_hi'), values)}


def dominates(p, q):
    return p != q and all(a <= b for a, b in zip(p, q))


def analyse(family, raw=None, dest=None):
    raw = raw or ROOT/'raw'/family
    sizes = json.loads((raw/'sizes.json').read_text())
    runtime, builds = {}, {}
    for r in csv.DictReader((raw/'runtime.csv').read_text().splitlines()):
        key = (int(r['size']), r['mode']), r['config'], int(r['round'])
        assert key not in runtime
        runtime[key] = int(r['ns'])/int(r['reps'])
    for r in csv.DictReader((raw/'build.csv').read_text().splitlines()):
        key = r['config'], r['phase'], int(r['round'])
        assert key not in builds
        builds[key] = int(r['wall_ns'])/1e6

    results, costs, winners = [], [], []
    variants = sorted({k[0] for k in sizes})
    # The independently timed Lake runtime is the reference by definition.
    # The verified identical R3 object supplies its controlled build costs.
    assert sizes['R3']
    for phase, rounds in [('screen', range(5)), ('follow', range(5, 14))]:
        times = {}
        for k, (_, c_bytes, text, exe, _) in sizes.items():
            cols = {'phase': phase, 'config': k, 'c_bytes': c_bytes, 'text_bytes': text, 'exe_bytes': exe}
            for part in ('lean', 'cleanLean', 'c', 'main', 'harness', 'link'):
                key = k[0] if part == 'lean' else k
                times[k, part] = [builds[key, part, i] for i in rounds]
            for part, stages in [('candidate', ('lean', 'c')),
                                 ('clean', ('cleanLean', 'c', 'main', 'harness', 'link'))]:
                times[k, part] = [sum(row) for row in zip(*(times[k, s] for s in stages))]
            for part in ('lean', 'c', 'candidate', 'link', 'clean'):
                cols.update(summary(part+'_ms', times[k, part]))
            costs.append(cols)
        for workload in sorted({w for w, _, _ in runtime}):
            n, mode = workload
            label = dict(phase=phase, size=n, mode=mode)
            runs = {k: [runtime[workload, k, i] for i in rounds] for k in [*sizes, 'Lake']}
            status = {}
            points = {}
            for k in sizes:
                points[k] = (median(runs[k]), median(times[k, 'candidate']), sizes[k][2])
            for k, run in runs.items():
                med, low, high = ratio(run, runs['Lake'])
                status[k] = 'pass' if high <= 1.05 else 'miss' if low > 1.05 else 'uncertain'
                front = k in points and not any(dominates(p, points[k]) for p in points.values())
                results.append(dict(**label, config=k, **summary('ns', run),
                                    **interval('vs_release', (med, low, high)), target=status[k],
                                    frontier=int(front), **interval('vs_R3', ratio(run, runs['R3'])),
                                    **interval('vs_same_R', ratio(run, runs['R'+k[-1]] if k != 'Lake' else runs['R3']))))
            for scope in SCOPES:
                eligible = defaultdict(list)
                for k in sizes:
                    if status[k] == 'pass':
                        eligible[k[0]].append(k)
                eligible['R'].append('R3')  # ordinary release, even when manual runtime is noisy
                def cost(k):
                    return median(times[k, scope])
                ref = min(eligible['R'], key=cost)
                possible = [k for k in sizes if k.startswith('R') and status[k] != 'miss']
                for v in variants:
                    row = dict(**label, scope=scope, variant=v, reference=ref,
                               ref_ms=round(cost(ref), 3))
                    if not eligible[v]:
                        winners.append(dict(**row, best='', ms='', ratio='', ratio_lo='', ratio_hi='',
                                            unresolved='', verdict='no confirmed setting'))
                        continue
                    best = min(eligible[v], key=cost)
                    bounds = ratio(times[best, scope], times[ref, scope])
                    unresolved = [k for k in possible if k != ref and cost(k) < cost(ref)
                                  and ratio(times[best, scope], times[k, scope])[2] >= 1]
                    verdict = 'reference' if v == 'R' else (
                        'saving' if bounds[2] < 1 and not unresolved else
                        'dearer' if bounds[1] > 1 else 'inconclusive')
                    winners.append(dict(**row, best=best, ms=round(cost(best), 3),
                                        **interval('ratio', bounds), unresolved=' '.join(unresolved), verdict=verdict))
    dest = dest or ROOT/family
    dest.mkdir(exist_ok=True)
    table(dest/'results.csv', results)
    table(dest/'costs.csv', costs)
    table(dest/'selection.csv', winners)


if __name__ == '__main__':
    for family in sys.argv[1:] or sorted(p.name for p in (ROOT/'raw').iterdir() if p.is_dir()):
        analyse(family)
