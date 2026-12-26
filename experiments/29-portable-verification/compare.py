"""Draw the two primary comparisons from the independent audit tables."""
import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
mpl.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "e29",
                     "font.size": 10, "text.color": "#172838",
                     "axes.edgecolor": "#d6dfe4", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False,
                     "xtick.color": "#465863", "ytick.color": "#172838"})


def records(path):
    with (root / path).open() as f:
        return list(csv.DictReader(f))


times = {r['job']: r for r in records('proofs/data/audit/matched.csv')}
scores = {(r['key'][-2:], int(r['limit']), int(r['cold'])): r
          for r in records('search/data/curves.csv')
          if r['tier'] == 'ok' and r['key'].startswith('compact-')}
assert len(times) == 9 and len(scores) == 36
fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5.5))
fig.subplots_adjust(left=.09, right=.98, bottom=.18, top=.79, wspace=.52)
for ax in (left, right):
    ax.grid(axis='x', color='#e5ebef')
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6)
    ax.spines['bottom'].set_visible(False)
    ax.set_ylim(12, -1)
    for y in (3.5, 7.9):
        ax.axhline(y, color='#dae1e5', lw=.8)

blue, light, amber = '#125774', '#7ec6c6', '#ba4b19'
left.set_title('Proof effort through maintenance', loc='left', weight='bold', pad=39)
left.set_xlim(0, 120)
left.set_xlabel('Active seconds through acceptance', labelpad=10)
right.set_title('Worst compaction time on reserve', loc='left', weight='bold', pad=39)
right.set_xlim(.32, 1.06)
right.set_xticks([.4, .5, .6, .7, .8, .9, 1])
right.set_xlabel('Ratio to Rust starter  ·  lower is better', labelpad=10)
right.axvline(1, color='#9ba9af', ls='--', lw=1)

for block in range(1, 4):
    base = (block - 1) * 4.4
    for i, route in enumerate('IPE'):
        y = base + .25 + 1.25*i
        key = f'{route}{block}'
        row = times[key]
        cold, changes, total = (float(row[k]) for k in ['cold', 'changes', 'through_accept'])
        assert abs(cold + changes - total) < 1e-6
        left.barh(y, cold, height=.8, color=blue, label="Initial" if key == 'I1' else None)
        left.barh(y, changes, height=.8, left=cold, color=light,
                  label="Changes" if key == 'I1' else None)
        left.text(total+2, y, f'{total:.1f}', va='center')
        left.text(-3, y, key, ha='right', va='center')
    for i, (route, cost) in enumerate([('A', 0), ('B', 0), ('C', 0), ('C', 1)]):
        y, key = base+i, f'{route}{block}'
        label = key + (' + setup' if cost else '')
        right.text(.30, y, label, ha='right', va='center')
        rows = [scores[key, limit, cost] for limit in (50, 105)]
        assert all(r['competitive'] == 'True' for r in rows)
        x, z = [float(r['worst']) for r in rows]
        right.plot([x, z], [y, y], color='#9ba9af', lw=1.3)
        right.scatter(x, y, marker='o', s=32, color=amber, label='50 s' if key == 'A1' else None)
        right.scatter(z, y, marker='D', s=30, color=blue, label='105 s' if key == 'A1' else None)
        if cost:
            assert rows[0]['pick'] == '-1'
            right.text(.97, y-.12, 'fallback', va='bottom', ha='right', fontsize=9)
for ax in (left, right):
    ax.set_yticks([])
    ax.legend(frameon=False, loc='lower left', bbox_to_anchor=(-.02, 1), ncol=2)
svg = root / 'comparison.svg'
fig.savefig(svg, metadata={'Date': None})
svg.write_text(''.join(line.rstrip() + '\n' for line in svg.read_text().splitlines()))
