"""Check archived coverage and compute pilot summaries from the paired observations."""
import csv
import json
import statistics as st
from collections import Counter
from io import StringIO
from common import DATA, ROOT, TASKS, WORK, digest
from controls import checker, fixtures
from generate import space
from measure import ORDER, SEEDS
from oracle import expected
from workers import identify


def read(file):
    return json.loads((DATA / file).read_bytes())


def summary(local=False, second=False):
    from library import family, SEEDS as EXTRA, ORDER as SHUFFLE
    prefix = "library-" if second else ""
    tasks = ("compact",) if second else TASKS
    seeds, order = (EXTRA, SHUFFLE) if second else (SEEDS, ORDER)
    c = read('controls.json')
    assert c['checker'] == digest(checker())
    builds = read(prefix+'builds.json')
    times = read(prefix+'times.json')
    workers = read(prefix+'workers.json')
    assert times['builds'] == digest((DATA/(prefix+'builds.json')).read_bytes())
    assert times['seeds'] == seeds and times['shuffle'] == order
    sources = {(t,k):src for t in tasks for k,src in (family() if second else space(t))}
    cases = [(t,k) for t,k in sources if k != 'baseline']
    assert [(b['task'],b['name']) for b in builds['builds']] == list(sources)
    for task in tasks:
        test = c['tasks'][task]
        assert test['spec'] == digest((ROOT/task/'Spec.lean').read_bytes())
        for name, src in fixtures(task):
            g = test['tests'][name]
            assert digest(src) == g['source'] and g['ok'] == (name == 'baseline')
        assert times['edge'][task] == expected(task, 0, True)
        assert times['sums'][task] == [expected(task, s) for s in seeds]
    rows = times['rounds']
    assert Counter((r['task'],r['name'],r['rep']) for r in rows) == Counter(
        (t,k,j) for t,k in cases for j in range(len(seeds)))
    for r in rows:
        assert sorted(r['order']) == sorted(r['ns']) == sorted(['baseline', r['name']])
        assert all(len(ts)==len(times['sums'][r['task']][r['rep']]) and min(ts)>0
                   for ts in r['ns'].values())
    output = StringIO()
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['task','name','text_bytes','worker_bytes','worker_hash','geomean','q1','q3'] +
                    [f'class{i}' for i in range(10)])
    for b in builds['builds']:
        t,k = b['task'], b['name']
        files = b['files']
        assert files['Solution.lean'] == digest(sources[t,k])
        assert files['Spec.lean'] == c['tasks'][t]['spec']
        assert files['Main.lean'] == digest((ROOT/t/'Main.lean').read_bytes())
        w = workers[t+'/'+k]
        if second:
            assert b['gate']['ok'] and b['gate']['source']==files['Solution.lean']
        if local:
            assert w == identify(WORK/t/k, files)
        if k == 'baseline':
            continue
        reps = [r for r in rows if r['task']==t and r['name']==k and r['rep']>0]
        ratios = [[x/y for x,y in zip(r['ns'][k],r['ns']['baseline'])] for r in reps]
        med = [st.median(xs) for xs in zip(*ratios)]
        q1, _, q3 = st.quantiles([st.geometric_mean(xs) for xs in ratios], method='inclusive')
        writer.writerow([t,k,b['text'],w['bytes'],w['worker']] +
                        [round(x,5) for x in [st.geometric_mean(med),q1,q3,*med]] + ['']*(10-len(med)))
    return output.getvalue()


if __name__ == '__main__':
    import sys
    second = '--library' in sys.argv
    out = summary('--local' in sys.argv, second)
    path = DATA/('library-summary.csv' if second else 'summary.csv')
    if '--check' in sys.argv:
        assert path.read_text() == out
    else:
        path.write_text(out)
    print('Pilot contracts, coverage, generator, oracles and summary checked')
