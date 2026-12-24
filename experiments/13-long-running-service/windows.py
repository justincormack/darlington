"""Plot the entire set of short runs, including the slow ones."""
import csv
from pathlib import Path

root=Path(__file__).resolve().parent
cols=[('low','ordinary','48k ordinary'),('busy','ordinary','128k ordinary'),
      ('history','ordinary','Time control'),('history','shift','Burst'),
      ('history','even','Redistributed')]
arms=['A','B','N','P']
names=['Original','Original + PGO','TCP_NODELAY','TCP_NODELAY + PGO']
colours=['#cee7e7','#43999c','#efa237','#a83b23']
paths=[[] for _ in colours]
svg=['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 648" width="1020" height="648" role="img" aria-labelledby="title desc">
<title id="title">Small-hit p99 for every one-second window</title>
<desc id="desc">Four builds and five workloads. Each row is a separate run. Warmer colours identify slower windows.</desc>
<rect width="1020" height="648" fill="#fff"/>
<g fill="#13364a" font-family="DejaVu Sans, sans-serif" font-size="14">''']

def text(x,y,label,**kw):
    attrs=' '.join(f'{k}="{v}"' for k,v in kw.items())
    svg.append(f'<text x="{x}" y="{y}" {attrs}>{label}</text>')

strong={'font-weight':'bold'}
text(22,34,'Small-hit p99 by second',**{'font-size':22},**strong)
text(22,58,'Each row follows one trial from left to right. Vertical gaps mark three-second phases.')
for i,label in enumerate(['≤25 µs','25–100 µs','100–500 µs','>500 µs']):
    x=510+i*121
    svg.append(f'<rect x="{x}" y="19" width="14" height="14" fill="{colours[i]}"/>')
    text(x+20,32,label)
for i,(_,_,name) in enumerate(cols):
    x=201+i*162
    text(x,93,name,**strong)
    for j in range(9):
        text(x+j*16+j//3*3+2,112,j+1,**{'font-size':12})
for i,name in enumerate(names):
    y=121+124*i
    text(20,y+44,arms[i],**{'font-size':20},**strong)
    text(20,y+65,name)
    for j in range(9):text(175,y+11+j*12,j+1,**{'font-size':11})
for tag in ['steady','history']:
    with (root/'data'/(tag+'-windows.csv')).open() as f:
        for r in csv.DictReader(f):
            i=next(i for i,(a,b,_) in enumerate(cols) if (a,b)==(r['tag'],r['mix']))
            j=int(r['sec'])
            x=201+i*162+j*16+j//3*3
            y=121+124*arms.index(r['arm'])+12*(int(r['seed'])%100-1)
            group=sum(float(r['small99'])>b for b in [25,100,500])
            paths[group].append(f'M{x} {y}h15v11h-15Z')
assert sum(map(len,paths))==4*5*9*9
for c,p in zip(colours,paths):
    svg.append(f'<path fill="{c}" d="{"".join(p)}"/>')
text(22,630,'The three history columns share schedules at 128k requests/s. Only the middle phase of Burst has 20% large hits.')
svg.append('</g></svg>')
(root/'windows.svg').write_text('\n'.join(svg)+'\n')
