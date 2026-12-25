"""Summarise the placement and capacity checks without rerunning compiled code."""
import csv
import io
import statistics as st
import sys
from collections import Counter

from analyse import read
from common import DATA
from sensitivity import NAMES, PADS, SEEDS


def table():
    data = read('sensitivity.json')
    assert data['seeds'] == SEEDS
    assert set(data['meta']) == set(NAMES)
    files = {r['name']:r['files'] for r in read('library-builds.json')['builds']}
    for name, rows in data['meta'].items():
        assert len({r['address']%64 for r in rows})==4
        assert len({r['size'] for r in rows})==1
        assert all(r['files']['Solution.c']==files[name]['Solution.c'] for r in rows)
    memory = read('capacity.json')
    assert set(memory)==set(files)
    for items in memory.values():
        assert len(items)==10
        assert [r['live'] for r in items]==[r['live'] for r in memory['baseline']]
        assert all(r['live']<=r['slots'] for r in items)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['name','pad','worker_mod64','control_mod64','geomean']+
                    [f'class{i}' for i in range(10)])
    for name in NAMES[1:]:
        for j,pad in enumerate(PADS):
            rounds = [r for r in data['rounds'] if r['name']==name and r['pad']==pad]
            assert [r['seed'] for r in rounds] == SEEDS
            assert Counter(r['seed']%10 for r in rounds[1:]) == Counter(range(10))
            assert all(sorted(r['order'])==sorted(r['ns'])==sorted(['baseline',name])
                       and all(min(v)>0 and len(v)==10 for v in r['ns'].values()) for r in rounds)
            med = [st.median(r['ns'][name][i]/r['ns']['baseline'][i] for r in rounds[1:])
                   for i in range(10)]
            writer.writerow([name,pad,data['meta'][name][j]['address']%64,
                             data['meta']['baseline'][j]['address']%64] +
                            [round(v,5) for v in [st.geometric_mean(med),*med]])
    return out.getvalue()


if __name__ == '__main__':
    text = table()
    dest = DATA/'sensitivity.csv'
    if '--check' in sys.argv:
        assert dest.read_text()==text
    else:
        dest.write_text(text)
