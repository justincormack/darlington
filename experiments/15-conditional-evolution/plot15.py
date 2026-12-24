"""Show the separate command timings and the economics of rolling back at step 15."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
import numpy as np

E=Path(__file__).resolve().parent
matplotlib.rcParams.update({
    'svg.hashsalt':'rg15','svg.fonttype':'none','font.family':'DejaVu Sans',
    'font.size':10,'text.color':'#153243','axes.labelcolor':'#153243',
    'xtick.color':'#445a66','ytick.color':'#445a66','axes.spines.top':False,
    'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#c1cdd2'})
def read(name):
    with (E/'data'/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))
def render():
    fig,(top,bottom)=plt.subplots(2,1,figsize=(10,7.7))
    fig.subplots_adjust(top=.79,left=.105,bottom=.155,right=.95,hspace=.51)
    fig.text(.049,.94,'When ripgrep stops checking for .git',size=19,weight='bold')
    fig.text(.05,.893,'At step 15 both maintainers keep the shortcut only where the metadata check still runs.',size=11)
    for ax in [top,bottom]:
        ax.set_xlim(-.4,30.4)
        ax.set_xticks(range(0,31,5))
        ax.grid(axis='y',color='#dde6e9')
        ax.axvspan(14.5,30.4,color='#f1f6f8',zorder=-5)
        ax.axhline(0,color='#8699a4',lw=.8)
        ax.axvline(14.5,color='#465f6e',ls=':',lw=1.4)
    teal,orange,blue='#00746b','#b34813','#5147a0'
    top.set_title('Time saved by B vs upstream',loc='left',size=12,weight='bold',pad=13)
    top.set_ylabel('Paired median (%)')
    for mix,label,color in [('default','Default search',teal),('relaxed','Relaxed search',orange)]:
        vals=[100*(1-float(r['median'])) for r in read('ratios') if r['pair']=='AB' and r['mix']==mix]
        top.plot(vals,label=label,color=color,marker='o',ms=4,lw=1.65)
    top.legend(frameon=False,ncol=2,loc='lower right',bbox_to_anchor=(1.02,1.015))
    bottom.set_title('Cumulative net vs upstream',loc='left',size=12,weight='bold',pad=13)
    bottom.set_ylabel('Seconds saved')
    bottom.set_xlabel('Upstream transition')
    for pair,label,color in [('AB','B direct',teal),('AC','C retained',blue)]:
        net=np.array([1000*float(r['attributed_s'])-float(r['cost_s'])
                      for r in read('cumulative') if r['pair']==pair])
        bottom.plot(net,label=label,color=color,lw=2.4)
        if pair=='AB':
            bottom.plot([14,30],[net[14]]*2,label='B rolls back',color=orange,ls='--',lw=2)
    bottom.legend(frameon=False,ncol=3,loc='lower right',bbox_to_anchor=(1.02,1.015))
    fig.text(.05,.059,'Model with 1,000 four-search bundles at every state. A second of elapsed effort costs one machine second.',size=9)
    fig.text(.05,.032,'Rollback is free from step 15. B and C run the same code, so differences in their measured savings include noise.',size=9)
    svg=E/'history.svg'
    fig.savefig(svg,metadata={'Date':None})
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig)
if __name__=='__main__':render()
