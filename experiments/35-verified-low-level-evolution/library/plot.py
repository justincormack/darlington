"""Plot cumulative maintainer time. Both evidence levels share the delivered line."""
from compare import budget
import csv
from statistics import median
import matplotlib.pyplot as plt

with open('bench/evolution.csv') as f:
    runs={(r['id'],r['regime'],r['shift'],r['block']):int(r['full_ns']) for r in csv.DictReader(f)}
fig,axes=plt.subplots(3,1,figsize=(9,6.6),sharex=True,height_ratios=[2,1,1],layout='constrained')
for j,(lang,label,col) in enumerate([('A','Rust','#2356a4'),('B','Assembly','#ba4c0b')]):
    t=budget[lang]+[365]
    axes[0].step([0]+t,list(range(7))+[6],where='post',label=label,color=col,linewidth=2)
    axes[0].scatter(t[:-1],range(1,7),color=col,s=26)
    for ax,mix in zip(axes[1:],['initial','shifted']):
        for pos,style in [('0','-'),('32','--')]:
            y=[median(runs[str(i+j),mix,pos,str(b)]/runs['0',mix,pos,str(b)] for b in range(1,10))
               for i in (0,0,0,2,2,6,6)]
            ax.step(t,y,where='post',color=col,ls=style,lw=1.9)
        ax.set_ylim(.94,1.06)
        ax.set_yticks([.95,1,1.05])
        ax.set_ylabel(mix.title()+' ratio')
axes[0].set_yticks(range(7),['Start','Baseline','Profile','Shift','Multiply-add','Layout trial','Alias caller'])
axes[0].legend(loc='lower right',frameon=False)
axes[0].set_title('Delivered milestones  ·  native and checked selections coincide',loc='left',weight='bold')
for ax in axes:
    ax.grid(alpha=.25)
    ax.spines[['top','right']].set_visible(False)
    ax.set_xlim(0,365)
axes[-1].set_xlabel('Cumulative maintainer seconds, excluding shared work')
axes[1].set_title('Client time relative to original Rust  ·  solid +0, dashed +32  ·  lower is faster',loc='left',fontsize=10)
fig.savefig('history.png',dpi=155)
