"""Show the decision boundary and what was paid before and during switches."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter
from statistics import median
root=Path(__file__).resolve().parent
def read(name,folder='data'):
    with (root/folder/f'{name}.csv').open() as f:return list(csv.DictReader(f))
def plot():
    matplotlib.rcParams.update({'svg.hashsalt':'rg16','svg.fonttype':'none','font.family':'DejaVu Sans',
        'font.size':10,'text.color':'#193744','axes.labelcolor':'#193744',
        'xtick.color':'#405968','ytick.color':'#405968','axes.spines.top':False,
        'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#b8cbd2'})
    teal,orange,blue='#007569','#b4481d','#49427e'
    fig,(ax,b)=plt.subplots(2,1,figsize=(10,7.6),gridspec_kw={'height_ratios':[1.08,1]})
    fig.subplots_adjust(top=.79,bottom=.138,left=.20,right=.942,hspace=.61)
    fig.text(.048,.94,'Nine switches across five ripgrep revisions',fontsize=19,weight='bold')
    fig.text(.05,.895,'The same workload schedule produced different results on two copies of the same files.',fontsize=11)
    ax.set_title('Mapped vs buffered duration',fontsize=12,loc='left',weight='bold',pad=12)
    ax.set_xlim(-.6,17.6)
    ax.set_ylim(-23,56)
    ax.set_xticks(range(18))
    ax.set_yticks([-20,0,20,40])
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#dce7ea')
    epochs=read('epochs')
    for start,end,step in [(0,4,0),(4,6,2),(6,11,15),(11,14,21),(14,18,30)]:
        ax.text((start+end-1)/2,49,'Step '+str(step),ha='center',va='center',fontsize=9)
        if start:ax.axvline(start-.5,color='#9caeb6',ls=':',lw=.95)
    ax.axhline(0,color='#8c9ba2',lw=1)
    for items,label,color,offset in [(epochs,'First copy',teal,-.19),(read('epochs','repeat'),'Fresh copy',orange,.19)]:
        ax.bar([int(r['epoch'])+offset for r in items],[100*(float(r['M_over_R'])-1) for r in items],
               color=color,width=.36,label=label)
    ax.legend(frameon=False,loc='lower right',ncol=2,bbox_to_anchor=(1.01,1.01))
    ax.set_xlabel('Workload period')
    ax.set_ylabel('Time difference')
    costs={r['policy']:(float(r['total_s']),float(r['switches_s'])) for r in read('cost')}
    costs['G']=tuple(median(float(r[k]) for r in read('eager')) for k in ['total_s','switches_s'])
    b.set_title('Preparation and switches, first run',loc='left',weight='bold',fontsize=12,pad=13)
    b.set_xlim(0,21.3)
    b.set_xticks(range(0,21,5))
    b.set_axisbelow(True)
    b.grid(axis='x',color='#dce7ea')
    b.set_yticks(range(5),['Git on demand','Patch on demand','Git in advance','Patch in advance','Caller flag'])
    b.tick_params(axis='y',length=0,pad=8)
    b.invert_yaxis()
    for j,k in enumerate('BLGCD'):
        total,sw=costs[k]
        b.barh(j,total-sw,.61,color=blue,label='At release' if j==0 else None)
        b.barh(j,sw,.61,left=total-sw,color=teal,label='At switch' if j==0 else None)
        b.text(total+.22,j,f'{total:.2f} s',va='center',fontsize=9)
    b.legend(frameon=False,ncol=2,loc='lower right',bbox_to_anchor=(1.01,1.01))
    b.set_xlabel('Total seconds over 18 periods')
    fig.text(.05,.037,'Includes activation and the measured cost of each additional build and check. Common upstream preparation is excluded.',size=9)
    path=root/'switches.svg'
    fig.savefig(path,metadata={'Date':None})
    path.write_text('\n'.join(x.rstrip() for x in path.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':plot()
