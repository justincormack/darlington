"""Render the frozen scale diagnostic. Mark synthetic module counts explicitly."""
import json
import statistics
from matplotlib import pyplot as plt
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'34','font.size':10})
rows=json.load(open('data/replay.json'))['scale']
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for ax in axes:
    ax.spines[['right','top']].set_visible(False)
    ax.grid(axis='y',alpha=.23)
    ax.set_ylabel('Median total time (µs)')
for method,color in [('G','#206875'),('P','#b95431')]:
    for density,style in [(0,':'),(1,'--'),(16,'-')]:
        pts=[(n,statistics.median(us)) for m,n,k,us in rows if m==method and k*16==n*density]
        axes[0].plot(*zip(*pts),ls=style,color=color,marker='.',label=f'{method}   {density}/16')
    pts=[(k,statistics.median(us)) for m,n,k,us in rows if m==method and n==256]
    axes[1].plot(*zip(*pts),color=color,marker='o',label={'G':'G   Search','P':'P   Named'}[method])
axes[0].set(yscale='log',xticks=[16,64,256],xlabel='Modules in portfolio',title='Cost by opportunity density · log scale')
axes[0].legend(ncol=2,fontsize=8,frameon=False)
axes[1].set(xticks=[0,32,64,128,192,256],xlabel='Applications',title='Same 256 modules · linear scale')
axes[1].legend(frameon=False)
fig.savefig('scale.svg',metadata={'Date':None})
from pathlib import Path
path=Path('scale.svg')
path.write_text('\n'.join(line.rstrip() for line in path.read_text().splitlines())+'\n')
