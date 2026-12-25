"""Per-history costs and workflow means. The horizontal axis is accounting order."""
import csv,sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from statistics import mean
base=Path(__file__).resolve().parent
mpl.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'darlington21','font.family':'DejaVu Sans',
                     'text.color':'#132c3e','xtick.color':'#425769','ytick.color':'#425769'})
colors=['#2052a2','#b44127','#008065','#724397']
titles=['A   Direct','B   Reference','C   Derivation','D   Free']
with (base/'data/history.csv').open() as f:rows=list(csv.DictReader(f))
assert all(r['chargeV']==r['chargeF'] and r['passF']==r['step'] for r in rows)
xs=list(range(1,7))
fig,axes=plt.subplots(2,2,figsize=(12.4,7.7),sharex=True)
fig.subplots_adjust(top=.81,hspace=.39,wspace=.16,left=.063,right=.98,bottom=.11)
fig.text(.06,.94,'What did each queue delivery cost?',size=20,weight='bold')
fig.text(.06,.89,'Seconds per history   /   Thin lines show the four blocks in each workflow',size=11)
fig.legend(handles=[Line2D([0],[0],color=c,linewidth=3,label=t) for c,t in zip(colors,titles)],
           loc='upper right',bbox_to_anchor=(.985,.97),ncol=2,frameon=False)
for ax,(field,title) in zip(axes.flat,[('chargeV','Both gates · cumulative'),
        ('seconds','Full turns · cumulative'),
        ('partialV','Both gates · marginal'),('partialT','Full turns · marginal')]):
    ax.set_title(title,fontsize=12,loc='left',weight='bold',pad=9)
    key={'partialV':'chargeV','partialT':'seconds'}.get(field,field)
    for i,a in enumerate('ABCD'):
        series=[]
        for b in '1234':
            vs=[float(r[key]) for r in rows if r['history']==b+a]
            if field.startswith('partial'):vs=[v-u for v,u in zip(vs,[0]+vs)]
            series.append(vs)
            ax.plot(xs,vs,color=colors[i],alpha=.17,lw=.9)
        ax.plot(xs,list(map(mean,zip(*series))),marker='os^D'[i],markersize=4.8,lw=1.9,color=colors[i])
    ax.set_xticks(xs,['Flat','Blocks','Mask','Overwrite','Merge','Port'])
    ax.tick_params(length=0,labelsize=9,pad=6,labelbottom=True)
    ax.set_ylim(bottom=0)
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color='#dce3e8',lw=.6)
    ax.set_axisbelow(True)
fig.text(.06,.028,'Milestones follow accounting order. Every first verified draft met the runtime limit. The direct combined and batch controls are separate.',fontsize=10)
p=base/'results.svg'
fig.savefig(p,metadata={'Date':None})
p.write_text(''.join(l.rstrip()+'\n' for l in p.read_text().splitlines()))
if len(sys.argv)>1:fig.savefig(sys.argv[1],dpi=90)
