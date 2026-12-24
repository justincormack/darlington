"""Recompute the tables from committed rows. Optionally check local large files."""
import sys
from tempfile import TemporaryDirectory
import common12 as io
import application
import grid_score
import placement12


def manifests(local):
    corpus = io.read('corpus')
    assert len(corpus) == len({r['sha'] for r in corpus}) == 6 * 799
    for a, digest in io.load('grid-freeze').items():
        assert io.sha(io.DATA / f'grid-{a}.json') == digest
    for group in ('first', 'shift', 'revision'):
        frozen = io.load(group + '-freeze')
        assert set(frozen) == set(application.SETS[group][0])
        rows = io.read(group + '-edges')
        for a, entry in frozen.items():
            assert io.sha(io.DATA / f'app-{a}.json') == entry['record']
            assert io.load('app-' + a)['metrics']['binary'] == entry['exe']
            cases = [r for r in rows if r['arm'] == a and r['binary'] == entry['exe']]
            assert [int(r['fixture']) for r in cases] == list(range(18))
            for r, ref in zip(cases, (c for c in rows if c['arm'] == 'A'), strict=True):
                assert all(r[k] == ref[k] for k in ('exit', 'stdout', 'stderr'))
        assert len(io.read('rg-' + group)) == 14 * 4 * len(frozen)
    for prefix, exe in [('app', 'rg'), ('grid', 'grid')]:
        for path in io.DATA.glob(prefix + '-[A-Z]*.json'):
            m = io.load(path.stem)
            d = io.WORK / path.stem
            if 'parent_sha' in m:
                parent = m.get('base', path.stem.split('-')[1][0] + 'r')
                p = io.load(prefix + '-' + parent)
                assert m['parent_sha'] == p.get('metrics', p)['binary']
            if local:
                assert io.sha(d / exe) == m.get('metrics', m)['binary'], path
                if 'parent_sha' in m:
                    assert io.sha(d / 'perf.data') == m['perf']
                    assert io.sha(d / 'perf.fdata') == m['fdata']
                if isinstance(m.get('training'), dict):
                    t = m['training']
                    assert io.sha(d / 'instrument') == t['instrument']['binary']
                    assert io.sha(d / 'merged.profdata') == t['profile']
                    assert [io.sha(f) for f in sorted((d / 'raw').glob('*.profraw'))] == t['raw']


def tables():
    saved = io.DATA
    with TemporaryDirectory() as directory:
        io.DATA = io.Path(directory)
        for path in saved.glob('*.csv'):
            if not path.name.endswith(('-cases.csv', '-phases.csv', '-score.csv', '-summary.csv')):
                io.shutil.copyfile(path, io.DATA / path.name)
        for tag in ('pilot', 'development', 'grid'):
            grid_score.analyse(tag)
        placement12.analyse()
        application.analyse('baseline', ['BA'])
        application.analyse('rg-dev', ['BA', 'HA', 'IA', 'HB'])
        for tag, (_, pairs) in application.SETS.items():
            application.analyse('rg-' + tag, pairs)
        for n in ('4', '52'):
            application.analyse('rg-layout' + n, [(x+n, y+n) for x, y in application.FACTOR])
        for path in saved.glob('*.csv'):
            assert path.read_bytes() == (io.DATA / path.name).read_bytes(), path
        io.DATA = saved


if __name__ == '__main__':
    manifests('--local' in sys.argv)
    tables()
    print('Manifests and recomputed tables agree.')
